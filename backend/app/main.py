import os
import re
import uuid
from decimal import Decimal, InvalidOperation
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = (
    os.getenv("SUPABASE_PUBLISHABLE_KEY")
    or os.getenv("SUPABASE_ANON_KEY")
)

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from backend/.env")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase URL or publishable key is missing from backend/.env")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    pool_recycle=1800,
    connect_args={"connect_timeout": 10}
)

security = HTTPBearer(auto_error=False)

app = FastAPI(
    title="HisaabBol API",
    description="Voice-first digital khata for Indian small businesses",
    version="1.0.1"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("FRONTEND_ORIGIN", "http://localhost:5173"),
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ============================================================
# AUTHENTICATION
# ============================================================

async def current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if not credentials:
        raise HTTPException(401, "Please log in first.")

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",
                headers={
                    "apikey": SUPABASE_KEY,
                    "Authorization": f"Bearer {credentials.credentials}"
                }
            )

        if response.status_code != 200:
            raise HTTPException(
                401,
                "Invalid or expired login session. Please log in again."
            )

        user = response.json()

        if not user.get("id"):
            raise HTTPException(401, "Invalid user session.")

        return user

    except httpx.HTTPError:
        raise HTTPException(
            503,
            "Supabase authentication is temporarily unavailable."
        )


# ============================================================
# DATABASE HELPERS
# ============================================================

def ensure_shop(user_id: str):
    with engine.begin() as conn:
        shop = conn.execute(
            text("""
                SELECT *
                FROM public.shops
                WHERE owner_id = :uid
                LIMIT 1
            """),
            {"uid": user_id}
        ).mappings().first()

        if shop:
            return dict(shop)

        shop_id = str(uuid.uuid4())

        conn.execute(
            text("""
                INSERT INTO public.shops (id, owner_id, shop_name)
                VALUES (:id, :uid, :name)
            """),
            {
                "id": shop_id,
                "uid": user_id,
                "name": "My Shop"
            }
        )

        result = conn.execute(
            text("""
                SELECT *
                FROM public.shops
                WHERE id = :id
            """),
            {"id": shop_id}
        ).mappings().one()

        return dict(result)


def money(value):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise HTTPException(400, "Invalid amount.")

    if not amount.is_finite() or amount <= 0:
        raise HTTPException(400, "Amount must be greater than zero.")

    if amount > Decimal("9999999999.99"):
        raise HTTPException(400, "Amount is too large.")

    return amount.quantize(Decimal("0.01"))


def normalize_text(value: str) -> str:
    """Normalize speech text and customer names for matching."""
    value = str(value or "").casefold().strip()

    # Convert Devanagari digits into ordinary digits.
    devanagari_digits = "०१२३४५६७८९"
    for index, digit in enumerate(devanagari_digits):
        value = value.replace(digit, str(index))

    # Normalize punctuation and repeated spaces.
    value = re.sub(r"[^\w₹]+", " ", value, flags=re.UNICODE)
    return " ".join(value.split())


def contains_phrase(text_value: str, phrase: str) -> bool:
    """Match whole words/phrases rather than accidental substrings."""
    normalized_phrase = normalize_text(phrase)
    if not normalized_phrase:
        return False

    return bool(
        re.search(
            r"(?<!\w)" + re.escape(normalized_phrase) + r"(?!\w)",
            text_value,
            flags=re.UNICODE
        )
    )


def identify_customer(phrase: str, customers):
    normalized_phrase = normalize_text(phrase)

    # Prefer the longest matching name to avoid matching a shorter
    # customer name inside a longer customer's name.
    ordered = sorted(
        customers,
        key=lambda item: len(normalize_text(item["name"])),
        reverse=True
    )

    for customer in ordered:
        name = normalize_text(customer["name"])
        if name and contains_phrase(normalized_phrase, name):
            return customer

    return None


def extract_amount(phrase: str):
    normalized = normalize_text(phrase)

    # Handles: 500, 1,500, 1500.50, ₹500, Rs. 500, INR 500.
    match = re.search(
        r"(?:₹|rs\.?|inr)?\s*([0-9][0-9,]*(?:\.\d{1,2})?)",
        phrase,
        flags=re.IGNORECASE
    )

    if not match:
        match = re.search(
            r"\b([0-9][0-9,]*(?:\.\d{1,2})?)\b",
            normalized
        )

    if not match:
        return None

    try:
        return str(money(match.group(1).replace(",", "")))
    except HTTPException:
        return None


# ============================================================
# REQUEST MODELS
# ============================================================

class ShopInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    shop_name: str = Field(min_length=2, max_length=120)
    phone: str | None = Field(default=None, max_length=20)


class CustomerInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=120)
    phone: str | None = Field(default=None, max_length=20)


class TransactionInput(BaseModel):
    customer_id: uuid.UUID
    transaction_type: str
    amount: Decimal
    description: str | None = Field(default=None, max_length=500)
    confirmed: bool = False
    idempotency_key: str = Field(min_length=8, max_length=128)


class VoiceInput(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/api/health")
def health():
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1")).scalar()

        return {
            "status": "healthy",
            "database": "connected",
            "query_result": result,
            "application": "HisaabBol API",
            "version": "1.0.1"
        }

    except Exception as exc:
        print(
            f"DATABASE HEALTH CHECK FAILED: "
            f"{type(exc).__name__}: {str(exc)[:500]}",
            flush=True
        )

        raise HTTPException(
            503,
            "Database connection failed. Check Render logs."
        )


# ============================================================
# SHOP MANAGEMENT
# ============================================================

@app.get("/api/shop")
async def get_shop(user=Depends(current_user)):
    return ensure_shop(user["id"])


@app.post("/api/shop")
async def update_shop(data: ShopInput, user=Depends(current_user)):
    shop = ensure_shop(user["id"])

    with engine.begin() as conn:
        result = conn.execute(
            text("""
                UPDATE public.shops
                SET shop_name = :name, phone = :phone
                WHERE id = :id AND owner_id = :uid
            """),
            {
                "name": data.shop_name,
                "phone": data.phone,
                "id": str(shop["id"]),
                "uid": user["id"]
            }
        )

        if result.rowcount == 0:
            raise HTTPException(404, "Shop not found.")

        updated = conn.execute(
            text("SELECT * FROM public.shops WHERE id = :id"),
            {"id": str(shop["id"])}
        ).mappings().one()

    return dict(updated)


# ============================================================
# CUSTOMER MANAGEMENT
# ============================================================

@app.get("/api/customers")
async def list_customers(user=Depends(current_user)):
    shop = ensure_shop(user["id"])

    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT
                    c.id,
                    c.name,
                    c.phone,
                    c.created_at,
                    COALESCE(b.outstanding_balance, 0) AS balance
                FROM public.customers AS c
                LEFT JOIN public.customer_balances AS b
                    ON b.customer_id = c.id
                    AND b.shop_id = c.shop_id
                WHERE c.shop_id = :shop
                ORDER BY c.name ASC
            """),
            {"shop": str(shop["id"])}
        ).mappings().all()

    return [dict(row) for row in rows]


@app.post("/api/customers")
async def create_customer(data: CustomerInput, user=Depends(current_user)):
    shop = ensure_shop(user["id"])
    name = data.name.strip()

    if not name:
        raise HTTPException(400, "Customer name is required.")

    normalized = normalize_text(name)
    customer_id = str(uuid.uuid4())

    with engine.begin() as conn:
        existing = conn.execute(
            text("""
                SELECT id
                FROM public.customers
                WHERE shop_id = :shop
                  AND normalized_name = :name
            """),
            {
                "shop": str(shop["id"]),
                "name": normalized
            }
        ).first()

        if existing:
            raise HTTPException(409, "This customer already exists.")

        conn.execute(
            text("""
                INSERT INTO public.customers
                    (id, shop_id, name, normalized_name, phone)
                VALUES
                    (:id, :shop, :name, :normalized, :phone)
            """),
            {
                "id": customer_id,
                "shop": str(shop["id"]),
                "name": name,
                "normalized": normalized,
                "phone": data.phone
            }
        )

    return {
        "success": True,
        "id": customer_id,
        "name": name,
        "phone": data.phone,
        "balance": "0.00"
    }


@app.get("/api/customers/{customer_id}")
async def customer_detail(
    customer_id: uuid.UUID,
    user=Depends(current_user)
):
    shop = ensure_shop(user["id"])

    with engine.connect() as conn:
        row = conn.execute(
            text("""
                SELECT
                    c.id,
                    c.name,
                    c.phone,
                    c.created_at,
                    COALESCE(b.outstanding_balance, 0) AS balance
                FROM public.customers AS c
                LEFT JOIN public.customer_balances AS b
                    ON b.customer_id = c.id
                    AND b.shop_id = c.shop_id
                WHERE c.id = :id AND c.shop_id = :shop
            """),
            {
                "id": str(customer_id),
                "shop": str(shop["id"])
            }
        ).mappings().first()

    if not row:
        raise HTTPException(404, "Customer not found.")

    return dict(row)


@app.put("/api/customers/{customer_id}")
async def update_customer(
    customer_id: uuid.UUID,
    data: CustomerInput,
    user=Depends(current_user)
):
    shop = ensure_shop(user["id"])
    name = data.name.strip()

    if not name:
        raise HTTPException(400, "Customer name is required.")

    normalized = normalize_text(name)

    with engine.begin() as conn:
        duplicate = conn.execute(
            text("""
                SELECT id
                FROM public.customers
                WHERE shop_id = :shop
                  AND normalized_name = :name
                  AND id != :id
            """),
            {
                "shop": str(shop["id"]),
                "name": normalized,
                "id": str(customer_id)
            }
        ).first()

        if duplicate:
            raise HTTPException(
                409,
                "Another customer already has this name."
            )

        result = conn.execute(
            text("""
                UPDATE public.customers
                SET name = :name,
                    normalized_name = :normalized,
                    phone = :phone
                WHERE id = :id AND shop_id = :shop
            """),
            {
                "name": name,
                "normalized": normalized,
                "phone": data.phone,
                "id": str(customer_id),
                "shop": str(shop["id"])
            }
        )

        if result.rowcount == 0:
            raise HTTPException(404, "Customer not found.")

    return {
        "success": True,
        "id": str(customer_id),
        "name": name
    }


# ============================================================
# TRANSACTION MANAGEMENT
# ============================================================

@app.get("/api/transactions")
async def list_transactions(
    limit: int = 100,
    user=Depends(current_user)
):
    shop = ensure_shop(user["id"])
    limit = max(1, min(limit, 500))

    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT
                    t.id,
                    t.transaction_uuid,
                    t.customer_id,
                    c.name AS customer_name,
                    t.transaction_type,
                    t.amount,
                    t.description,
                    t.created_at
                FROM public.transactions AS t
                JOIN public.customers AS c
                    ON c.id = t.customer_id
                    AND c.shop_id = t.shop_id
                WHERE t.shop_id = :shop
                ORDER BY t.created_at DESC
                LIMIT :limit
            """),
            {
                "shop": str(shop["id"]),
                "limit": limit
            }
        ).mappings().all()

    return [dict(row) for row in rows]


@app.post("/api/transactions")
async def create_transaction(
    data: TransactionInput,
    user=Depends(current_user)
):
    if not data.confirmed:
        raise HTTPException(400, "Explicit confirmation is required.")

    if data.transaction_type not in ("credit", "repayment"):
        raise HTTPException(400, "Type must be credit or repayment.")

    amount = money(data.amount)
    shop = ensure_shop(user["id"])

    transaction_id = str(uuid.uuid4())
    transaction_uuid = str(uuid.uuid4())

    try:
        with engine.begin() as conn:
            customer = conn.execute(
                text("""
                    SELECT id, name
                    FROM public.customers
                    WHERE id = :customer AND shop_id = :shop
                """),
                {
                    "customer": str(data.customer_id),
                    "shop": str(shop["id"])
                }
            ).mappings().first()

            if not customer:
                raise HTTPException(
                    404,
                    "Customer not found in your shop."
                )

            previous = conn.execute(
                text("""
                    SELECT
                        id,
                        transaction_uuid,
                        customer_id,
                        transaction_type,
                        amount,
                        description,
                        created_at
                    FROM public.transactions
                    WHERE shop_id = :shop
                      AND idempotency_key = :key
                """),
                {
                    "shop": str(shop["id"]),
                    "key": data.idempotency_key
                }
            ).mappings().first()

            if previous:
                return {
                    "success": True,
                    "duplicate": True,
                    "transaction": dict(previous)
                }

            conn.execute(
                text("""
                    INSERT INTO public.transactions (
                        id,
                        transaction_uuid,
                        shop_id,
                        customer_id,
                        transaction_type,
                        amount,
                        description,
                        idempotency_key
                    )
                    VALUES (
                        :id,
                        :uuid,
                        :shop,
                        :customer,
                        :type,
                        :amount,
                        :description,
                        :key
                    )
                """),
                {
                    "id": transaction_id,
                    "uuid": transaction_uuid,
                    "shop": str(shop["id"]),
                    "customer": str(data.customer_id),
                    "type": data.transaction_type,
                    "amount": amount,
                    "description": data.description,
                    "key": data.idempotency_key
                }
            )

    except IntegrityError:
        raise HTTPException(
            409,
            "This transaction was already submitted."
        )

    return {
        "success": True,
        "transaction_id": transaction_id,
        "customer_name": customer["name"],
        "transaction_type": data.transaction_type,
        "amount": str(amount),
        "message": "Transaction saved successfully."
    }


@app.get("/api/customers/{customer_id}/transactions")
async def customer_transactions(
    customer_id: uuid.UUID,
    user=Depends(current_user)
):
    shop = ensure_shop(user["id"])

    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT
                    id,
                    transaction_uuid,
                    transaction_type,
                    amount,
                    description,
                    created_at
                FROM public.transactions
                WHERE customer_id = :customer
                  AND shop_id = :shop
                ORDER BY created_at DESC
            """),
            {
                "customer": str(customer_id),
                "shop": str(shop["id"])
            }
        ).mappings().all()

    return [dict(row) for row in rows]


# ============================================================
# DASHBOARD
# ============================================================

@app.get("/api/dashboard")
async def dashboard(user=Depends(current_user)):
    shop = ensure_shop(user["id"])

    with engine.connect() as conn:
        summary = conn.execute(
            text("""
                SELECT
                    (
                        SELECT COUNT(*)
                        FROM public.customers
                        WHERE shop_id = :shop
                    ) AS total_customers,
                    COALESCE(
                        (
                            SELECT SUM(outstanding_balance)
                            FROM public.customer_balances
                            WHERE shop_id = :shop
                        ),
                        0
                    ) AS outstanding
            """),
            {"shop": str(shop["id"])}
        ).mappings().one()

        totals = conn.execute(
            text("""
                SELECT
                    COALESCE(
                        SUM(CASE
                            WHEN transaction_type = 'credit'
                            THEN amount ELSE 0
                        END), 0
                    ) AS total_credit,
                    COALESCE(
                        SUM(CASE
                            WHEN transaction_type = 'repayment'
                            THEN amount ELSE 0
                        END), 0
                    ) AS total_repayment,
                    COALESCE(
                        SUM(CASE
                            WHEN transaction_type = 'credit'
                             AND created_at::date = CURRENT_DATE
                            THEN amount ELSE 0
                        END), 0
                    ) AS today_credit,
                    COALESCE(
                        SUM(CASE
                            WHEN transaction_type = 'repayment'
                             AND created_at::date = CURRENT_DATE
                            THEN amount ELSE 0
                        END), 0
                    ) AS today_repayment
                FROM public.transactions
                WHERE shop_id = :shop
            """),
            {"shop": str(shop["id"])}
        ).mappings().one()

    return {
        "total_customers": summary["total_customers"],
        "outstanding": str(summary["outstanding"]),
        "total_credit": str(totals["total_credit"]),
        "total_repayment": str(totals["total_repayment"]),
        "today_credit": str(totals["today_credit"]),
        "today_repayment": str(totals["today_repayment"])
    }


# ============================================================
# VOICE ASSISTANT
# ============================================================

@app.post("/api/voice/interpret")
async def interpret_voice(
    payload: VoiceInput,
    user=Depends(current_user)
):
    phrase = payload.text.strip()

    if not phrase:
        raise HTTPException(400, "Please provide a voice command.")

    normalized_phrase = normalize_text(phrase)
    shop = ensure_shop(user["id"])

    with engine.connect() as conn:
        customers = conn.execute(
            text("""
                SELECT id, name, normalized_name
                FROM public.customers
                WHERE shop_id = :shop
            """),
            {"shop": str(shop["id"])}
        ).mappings().all()

    customer = identify_customer(phrase, customers)
    amount = extract_amount(phrase)

    repayment_words = (
        "wapas", "vaapas", "vapas", "jama", "jamah",
        "paid", "repay", "repaid", "returned", "return",
        "de diye", "de diya", "diye", "diya",
        "bheje", "bhej diye", "lautaye", "chukaya",
        "payment received", "paise diye", "paisa diya"
    )

    credit_words = (
        "udhaar", "udhar", "udhhar", "borrow",
        "borrowed", "credit", "liya", "liye",
        "lena", "diya udhaar", "gave", "lend",
        "lent", "loan"
    )

    balance_words = (
        "balance", "baaki", "baki", "due",
        "outstanding", "kitna baaki", "kitna dena",
        "hisab batao", "hisaab batao"
    )

    is_repayment = any(
        contains_phrase(normalized_phrase, word)
        for word in repayment_words
    )

    is_balance = any(
        contains_phrase(normalized_phrase, word)
        for word in balance_words
    )

    is_credit = any(
        contains_phrase(normalized_phrase, word)
        for word in credit_words
    )

    # Prioritize repayment, then balance enquiry, then new credit.
    if is_repayment:
        intent = "record_repayment"
    elif is_balance:
        intent = "get_customer_balance"
    elif is_credit:
        intent = "create_credit"
    elif contains_phrase(normalized_phrase, "kitna"):
        intent = "get_customer_balance"
    else:
        intent = "unknown"

    if intent == "unknown":
        return {
            "intent": "unknown",
            "customer_id": str(customer["id"]) if customer else None,
            "customer_name": customer["name"] if customer else None,
            "amount": amount,
            "requires_confirmation": False,
            "missing_fields": ["intent"],
            "clarification_message": (
                "Please say whether this is new udhaar, "
                "a repayment, or a balance enquiry."
            )
        }

    if not customer:
        return {
            "intent": intent,
            "customer_id": None,
            "customer_name": None,
            "amount": amount,
            "requires_confirmation": False,
            "missing_fields": ["customer"],
            "clarification_message": (
                "I couldn't identify the customer. "
                "Please check the name or add the customer first."
            )
        }

    if intent == "get_customer_balance":
        with engine.connect() as conn:
            balance = conn.execute(
                text("""
                    SELECT COALESCE(outstanding_balance, 0)
                    FROM public.customer_balances
                    WHERE customer_id = :customer
                      AND shop_id = :shop
                """),
                {
                    "customer": str(customer["id"]),
                    "shop": str(shop["id"])
                }
            ).scalar_one_or_none()

        return {
            "intent": intent,
            "customer_id": str(customer["id"]),
            "customer_name": customer["name"],
            "balance": str(balance or 0),
            "requires_confirmation": False,
            "missing_fields": [],
            "clarification_message": None
        }

    if amount is None:
        return {
            "intent": intent,
            "customer_id": str(customer["id"]),
            "customer_name": customer["name"],
            "amount": None,
            "requires_confirmation": False,
            "missing_fields": ["amount"],
            "clarification_message": "Please tell me the amount."
        }

    transaction_type = (
        "repayment" if intent == "record_repayment" else "credit"
    )

    return {
        "intent": intent,
        "customer_id": str(customer["id"]),
        "customer_name": customer["name"],
        "amount": amount,
        "transaction_type": transaction_type,
        "requires_confirmation": True,
        "missing_fields": [],
        "clarification_message": (
            f"Please review: {customer['name']} - "
            f"₹{amount} - "
            f"{'repayment' if transaction_type == 'repayment' else 'new udhaar'}."
        )
    }


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():
    return {
        "message": "HisaabBol API is running",
        "docs": "/docs"
    }
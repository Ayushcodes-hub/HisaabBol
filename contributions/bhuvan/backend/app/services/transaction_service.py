
from datetime import date, datetime, time, timedelta
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Customer, Transaction
from ..schemas import TransactionCreate


def create_transaction(
    db: Session,
    transaction_data: TransactionCreate,
):
    """Create and save a transaction for an existing customer."""

    customer = db.get(Customer, transaction_data.customer_id)

    if customer is None:
        raise LookupError("Customer not found.")

    if not customer.is_active:
        raise ValueError("Cannot add a transaction to an inactive customer.")

    transaction_values = transaction_data.model_dump(
        exclude={"transaction_date"}
    )

    transaction = Transaction(
        **transaction_values,
        transaction_date=(
            transaction_data.transaction_date or datetime.now().astimezone()
        ),
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return transaction


def search_transactions(
    customer_id=None,
    transaction_type=None,
    start_date=None,
    end_date=None,
    limit=50,
    offset=0,
    db: Session | None = None,
):
    """Search transactions with optional filters."""

    if db is None:
        raise ValueError("A database session is required.")

    statement = select(Transaction)

    if customer_id is not None:
        statement = statement.where(
            Transaction.customer_id == customer_id
        )

    if transaction_type is not None:
        statement = statement.where(
            Transaction.transaction_type == transaction_type
        )

    if start_date is not None:
        start_datetime = datetime.combine(start_date, time.min)
        statement = statement.where(
            Transaction.transaction_date >= start_datetime
        )

    if end_date is not None:
        end_datetime = datetime.combine(
            end_date + timedelta(days=1),
            time.min,
        )
        statement = statement.where(
            Transaction.transaction_date < end_datetime
        )

    statement = (
        statement
        .order_by(Transaction.transaction_date.desc())
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()


def export_transactions(
    customer_id=None,
    start_date=None,
    end_date=None,
):
    """Export integration will be added after the search API."""

    raise NotImplementedError(
        "Transaction export integration is pending."
    )

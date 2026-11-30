
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import TransactionCreate, TransactionResponse
from ..services.transaction_service import (
    create_transaction,
    search_transactions,
    export_transactions,
)

router = APIRouter(
    prefix="/api/transactions",
    tags=["Transactions"]
)


# Create a transaction
@router.post(
    "",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_transaction(
    transaction_data: TransactionCreate,
    db: Session = Depends(get_db),
):
    try:
        return create_transaction(db, transaction_data)

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# Search transactions
@router.get("/search", response_model=list[TransactionResponse])
def transaction_search(
    customer_id: int | None = Query(default=None, ge=1),
    transaction_type: Literal["GIVEN", "RECEIVED"] | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    if (start_date is None) != (end_date is None):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide both start_date and end_date.",
        )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be after end_date.",
        )

    return search_transactions(
        customer_id=customer_id,
        transaction_type=transaction_type,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
        db=db,
    )


# Export transactions (integration pending)
@router.get("/export")
def transaction_export(
    customer_id: int | None = Query(default=None, ge=1),
    start_date: date | None = None,
    end_date: date | None = None,
):
    if (start_date is None) != (end_date is None):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide both start_date and end_date.",
        )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be after end_date.",
        )

    try:
        return export_transactions(
            customer_id,
            start_date,
            end_date,
        )
    except NotImplementedError:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Transaction export integration is pending.",
        )

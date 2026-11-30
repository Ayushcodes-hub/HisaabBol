
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
)
from ..services.customer_service import (
    create_customer,
    get_all_customers,
    get_customer_by_id,
    update_customer,
    get_customer_statement,
)

router = APIRouter(
    prefix="/api/customers",
    tags=["Customers"]
)


# Create a new customer
@router.post(
    "",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
):
    return create_customer(db, customer_data)


# List customers
@router.get("", response_model=list[CustomerResponse])
def list_customers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return get_all_customers(db, skip, limit)


# Get one customer
@router.get("/{customer_id}", response_model=CustomerResponse)
def customer_details(
    customer_id: int,
    db: Session = Depends(get_db),
):
    customer = get_customer_by_id(db, customer_id)

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found."
        )

    return customer


# Update customer details
@router.put("/{customer_id}", response_model=CustomerResponse)
def edit_customer(
    customer_id: int,
    update_data: CustomerUpdate,
    db: Session = Depends(get_db),
):
    customer = get_customer_by_id(db, customer_id)

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found."
        )

    if not update_data.model_fields_set:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one field to update."
        )

    return update_customer(db, customer, update_data)


# Customer statement
@router.get("/{customer_id}/statement")
def customer_statement(customer_id: str):
    try:
        return get_customer_statement(customer_id)
    except NotImplementedError:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Customer statement integration is pending."
        )

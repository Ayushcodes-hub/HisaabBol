
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Customer
from ..schemas import CustomerCreate, CustomerUpdate


def create_customer(db: Session, customer_data: CustomerCreate):
    """Create and save a new customer."""

    customer = Customer(**customer_data.model_dump())

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


def get_all_customers(
    db: Session,
    skip: int = 0,
    limit: int = 50,
):
    """Retrieve customers with pagination."""

    statement = (
        select(Customer)
        .where(Customer.is_active.is_(True))
        .order_by(Customer.id)
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()


def get_customer_by_id(db: Session, customer_id: int):
    """Retrieve one customer using their ID."""

    return db.get(Customer, customer_id)


def update_customer(
    db: Session,
    customer: Customer,
    update_data: CustomerUpdate,
):
    """Update an existing customer's information."""

    changes = update_data.model_dump(exclude_unset=True)

    for field, value in changes.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)

    return customer


def get_customer_statement(customer_id: str):
    """
    Statement integration will be connected to the
    central accounting service after ledger implementation.
    """

    raise NotImplementedError(
        "Customer statement integration is pending."
    )

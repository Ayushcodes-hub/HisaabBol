
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    DateTime,
    Text,
    Numeric,
    ForeignKey,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="check_transaction_amount_positive"
        ),
        CheckConstraint(
            "transaction_type IN ('GIVEN', 'RECEIVED')",
            name="check_transaction_type"
        ),
    )

    # Unique transaction ID
    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    # Customer associated with this transaction
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"),
        nullable=False,
        index=True
    )

    # Transaction details
    transaction_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # When the transaction occurred
    transaction_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # When the record was created
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationship with Customer
    customer: Mapped["Customer"] = relationship(
        back_populates="transactions"
    )

    def __repr__(self):
        return (
            f"<Transaction(id={self.id}, "
            f"type={self.transaction_type}, "
            f"amount={self.amount})>"
        )

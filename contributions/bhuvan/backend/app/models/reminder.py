
from datetime import date, datetime

from sqlalchemy import (
    String,
    Date,
    DateTime,
    Text,
    ForeignKey,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class Reminder(Base):
    __tablename__ = "reminders"

    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING', 'SENT', 'CANCELLED')",
            name="check_reminder_status"
        ),
    )

    # Unique reminder ID
    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    # Customer associated with this reminder
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"),
        nullable=False,
        index=True
    )

    # Reminder information
    message: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    due_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="PENDING",
        nullable=False
    )

    # Reminder delivery information
    channel: Mapped[str] = mapped_column(
        String(30),
        default="WHATSAPP",
        nullable=False
    )

    sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationship with Customer
    customer: Mapped["Customer"] = relationship(
        back_populates="reminders"
    )

    def __repr__(self):
        return (
            f"<Reminder(id={self.id}, "
            f"customer_id={self.customer_id}, "
            f"status={self.status})>"
        )

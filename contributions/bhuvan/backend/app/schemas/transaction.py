
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TransactionCreate(BaseModel):
    customer_id: int = Field(gt=0)

    transaction_type: Literal["GIVEN", "RECEIVED"]

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    description: str | None = None

    transaction_date: datetime | None = None


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    transaction_type: str
    amount: Decimal
    description: str | None
    transaction_date: datetime
    created_at: datetime

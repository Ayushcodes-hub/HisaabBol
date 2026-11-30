
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..services.reminder_service import (
    get_reminders,
    prepare_reminder,
)

router = APIRouter(
    prefix="/api/reminders",
    tags=["Reminders"]
)


class ReminderPrepareRequest(BaseModel):
    customer_id: str = Field(min_length=1)


@router.get("")
def list_reminders():
    try:
        return get_reminders()
    except NotImplementedError:
        raise HTTPException(
            status_code=501,
            detail="Reminder listing integration is pending."
        )


@router.post("/prepare")
def create_reminder(request: ReminderPrepareRequest):
    try:
        return prepare_reminder(request.customer_id)
    except NotImplementedError:
        raise HTTPException(
            status_code=501,
            detail="Reminder preparation integration is pending."
        )


from datetime import date

from fastapi import APIRouter, HTTPException

from ..services.report_service import (
    get_daily_report,
    get_summary_report,
    get_trends_report,
)

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)


@router.get("/daily")
def daily_report(report_date: date | None = None):
    try:
        return get_daily_report(report_date)
    except NotImplementedError:
        raise HTTPException(
            status_code=501,
            detail="Daily report integration is pending."
        )


@router.get("/summary")
def summary_report(
    start_date: date | None = None,
    end_date: date | None = None
):
    if (start_date is None) != (end_date is None):
        raise HTTPException(
            status_code=400,
            detail="Provide both start_date and end_date."
        )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="start_date cannot be after end_date."
        )

    try:
        return get_summary_report(start_date, end_date)
    except NotImplementedError:
        raise HTTPException(
            status_code=501,
            detail="Summary report integration is pending."
        )


@router.get("/trends")
def trends_report(period: int = 30):
    if period not in (7, 30, 90):
        raise HTTPException(
            status_code=422,
            detail="Period must be 7, 30, or 90."
        )

    try:
        return get_trends_report(period)
    except NotImplementedError:
        raise HTTPException(
            status_code=501,
            detail="Trends report integration is pending."
        )

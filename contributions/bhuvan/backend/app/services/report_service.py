from datetime import date


def get_daily_report(report_date: date | None = None):
    """
    Fetch daily report using the core accounting services.

    Integration with Ayush's core services is pending.
    """
    raise NotImplementedError(
        "Daily report service is not connected yet."
    )


def get_summary_report(
    start_date: date | None = None,
    end_date: date | None = None
):
    """
    Fetch business summary using the core accounting services.
    """
    raise NotImplementedError(
        "Summary report service is not connected yet."
    )


def get_trends_report(period: int = 30):
    """
    Fetch business trends using the core accounting services.
    """
    raise NotImplementedError(
        "Trends report service is not connected yet."
    )
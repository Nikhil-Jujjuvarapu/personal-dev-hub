from datetime import UTC, datetime, timedelta


def next_review_at(score: float | None, *, now: datetime | None = None) -> datetime:
    """Schedule review earlier after weak retrieval and later after strong recall."""
    now = now or datetime.now(UTC)
    if score is None:
        interval_days = 2
    elif score < 0.5:
        interval_days = 1
    elif score < 0.75:
        interval_days = 3
    elif score < 0.9:
        interval_days = 7
    else:
        interval_days = 14
    return now + timedelta(days=interval_days)

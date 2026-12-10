from datetime import datetime, timezone

from fastapi import HTTPException, status
def to_utc(value: datetime | None) -> datetime | None:
    """Convert a datetime to UTC. A value without timezone is treated as UTC."""
    if value is None:
        return None
    if value.tzinfo is None or value.utcoffset() is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def normalize_range(start: datetime | None, end: datetime | None):
    """Return (start, end) in UTC and reject ranges where start is after end."""
    start, end = to_utc(start), to_utc(end)
    if start is not None and end is not None and start > end:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="start must be earlier than or equal to end",
        )
    return start, end

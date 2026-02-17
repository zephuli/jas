"""Date and time utility functions."""

from datetime import datetime, timedelta


def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M") -> str:
    """Format datetime to string.

    Args:
        dt: Datetime to format
        format_str: Format string

    Returns:
        Formatted string
    """
    return dt.strftime(format_str)


def parse_datetime(date_str: str, format_str: str = "%Y-%m-%d %H:%M") -> datetime:
    """Parse string to datetime.

    Args:
        date_str: String to parse
        format_str: Format string

    Returns:
        Parsed datetime
    """
    return datetime.strptime(date_str, format_str)


def get_today() -> datetime:
    """Get today's date at midnight."""
    return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)


def get_week_range(date: datetime | None = None) -> tuple[datetime, datetime]:
    """Get start and end of week for given date.

    Args:
        date: Date to get week for (defaults to today)

    Returns:
        Tuple of (start_of_week, end_of_week)
    """
    if date is None:
        date = datetime.now()

    # Get Monday of this week
    start = date - timedelta(days=date.weekday())
    start = start.replace(hour=0, minute=0, second=0, microsecond=0)

    # Get Sunday of this week
    end = start + timedelta(days=6, hours=23, minutes=59, seconds=59)

    return start, end


def minutes_to_hours_str(minutes: int) -> str:
    """Convert minutes to human-readable hours/minutes string.

    Args:
        minutes: Number of minutes

    Returns:
        Formatted string like "2h 30m"
    """
    hours = minutes // 60
    mins = minutes % 60

    if hours > 0 and mins > 0:
        return f"{hours}h {mins}m"
    elif hours > 0:
        return f"{hours}h"
    else:
        return f"{mins}m"

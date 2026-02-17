"""iCal synchronization."""

from datetime import datetime
from pathlib import Path

from icalendar import Calendar

from jas.database.models import CalendarEvent


def parse_ical_file(file_path: Path) -> list[CalendarEvent]:
    """Parse an iCal file and extract events.

    Args:
        file_path: Path to iCal file

    Returns:
        List of CalendarEvent objects
    """
    if not file_path.exists():
        return []

    with open(file_path, "rb") as f:
        cal = Calendar.from_ical(f.read())

    events = []

    for component in cal.walk():
        if component.name == "VEVENT":
            event = parse_event_component(component)
            if event:
                events.append(event)

    return events


def parse_event_component(component) -> CalendarEvent | None:
    """Parse a VEVENT component into a CalendarEvent.

    Args:
        component: VEVENT component

    Returns:
        CalendarEvent or None if parsing fails
    """
    try:
        uid = str(component.get("uid", ""))
        title = str(component.get("summary", "Untitled Event"))

        # Parse start and end times
        dtstart = component.get("dtstart")
        dtend = component.get("dtend")

        if not dtstart:
            return None

        start_time = dtstart.dt
        if isinstance(start_time, datetime):
            start_dt = start_time
        else:
            # Handle date-only events
            start_dt = datetime.combine(start_time, datetime.min.time())

        if dtend:
            end_time = dtend.dt
            if isinstance(end_time, datetime):
                end_dt = end_time
            else:
                end_dt = datetime.combine(end_time, datetime.min.time())
        else:
            # Default to 1 hour duration
            from datetime import timedelta
            end_dt = start_dt + timedelta(hours=1)

        # Optional fields
        location = str(component.get("location", "")) if component.get("location") else None
        description = str(component.get("description", "")) if component.get("description") else None

        return CalendarEvent(
            event_uid=uid,
            title=title,
            start_time=start_dt,
            end_time=end_dt,
            location=location,
            description=description,
        )

    except Exception as e:
        print(f"Error parsing event: {e}")
        return None


def sync_ical_file(file_path: Path) -> int:
    """Sync events from an iCal file to the database.

    Args:
        file_path: Path to iCal file

    Returns:
        Number of events synced
    """
    events = parse_ical_file(file_path)

    count = 0
    for event in events:
        event.save()
        count += 1

    return count


def sync_all_sources(sources: list[str]) -> int:
    """Sync events from multiple iCal sources.

    Args:
        sources: List of file paths

    Returns:
        Total number of events synced
    """
    total = 0

    for source in sources:
        path = Path(source).expanduser()
        if path.exists():
            count = sync_ical_file(path)
            total += count

    return total

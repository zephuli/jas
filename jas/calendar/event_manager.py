"""Calendar event management."""

from datetime import datetime, timedelta

from jas.database.models import CalendarEvent


class EventManager:
    """Manages calendar events."""

    def get_events_for_day(self, date: datetime) -> list[CalendarEvent]:
        """Get all events for a specific day.

        Args:
            date: Date to get events for

        Returns:
            List of events
        """
        start = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)

        return CalendarEvent.get_upcoming(start, end)

    def get_events_for_week(self, date: datetime) -> list[CalendarEvent]:
        """Get all events for a week.

        Args:
            date: Date within the week

        Returns:
            List of events
        """
        # Get Monday of the week
        start = date - timedelta(days=date.weekday())
        start = start.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=7)

        return CalendarEvent.get_upcoming(start, end)

    def get_upcoming_events(self, hours: int = 24) -> list[CalendarEvent]:
        """Get upcoming events within specified hours.

        Args:
            hours: Number of hours to look ahead

        Returns:
            List of upcoming events
        """
        now = datetime.now()
        end = now + timedelta(hours=hours)

        return CalendarEvent.get_upcoming(now, end)

    def get_current_event(self) -> CalendarEvent | None:
        """Get the event happening right now.

        Returns:
            Current event or None
        """
        now = datetime.now()

        from jas.database.connection import get_db

        db = get_db()
        row = db.fetch_one(
            """
            SELECT * FROM calendar_events
            WHERE start_time <= ? AND end_time > ?
            ORDER BY start_time
            LIMIT 1
            """,
            (now.isoformat(), now.isoformat()),
        )

        return CalendarEvent.from_row(row) if row else None

    def get_next_event(self) -> CalendarEvent | None:
        """Get the next upcoming event.

        Returns:
            Next event or None
        """
        now = datetime.now()

        from jas.database.connection import get_db

        db = get_db()
        row = db.fetch_one(
            """
            SELECT * FROM calendar_events
            WHERE start_time > ?
            ORDER BY start_time
            LIMIT 1
            """,
            (now.isoformat(),),
        )

        return CalendarEvent.from_row(row) if row else None

    def is_time_available(self, start: datetime, end: datetime) -> bool:
        """Check if a time slot is available (no events).

        Args:
            start: Start time
            end: End time

        Returns:
            True if available
        """
        from jas.database.connection import get_db

        db = get_db()
        row = db.fetch_one(
            """
            SELECT COUNT(*) as count FROM calendar_events
            WHERE (start_time < ? AND end_time > ?)
               OR (start_time >= ? AND start_time < ?)
            """,
            (end.isoformat(), start.isoformat(), start.isoformat(), end.isoformat()),
        )

        return row["count"] == 0 if row else True

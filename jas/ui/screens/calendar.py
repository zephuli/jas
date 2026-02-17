"""Calendar screen."""

from datetime import datetime, timedelta

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, ListView, ListItem, Static

from jas.calendar.event_manager import EventManager
from jas.calendar.ical_sync import sync_all_sources
from jas.config import get_config
from jas.database.models import CalendarEvent, Note
from jas.notes.manager import NotesManager


class CalendarScreen(Screen):
    """Calendar view screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("s", "sync", "Sync"),
        Binding("r", "refresh", "Refresh"),
        Binding("left", "prev_day", "Previous Day"),
        Binding("right", "next_day", "Next Day"),
    ]

    def __init__(self):
        """Initialize screen."""
        super().__init__()
        self.current_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        self._event_data_manager = EventManager()

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Calendar", classes="title")
            yield Static("", id="date-display")
            with Horizontal(classes="buttons-container"):
                yield Button("< Previous Day", id="prev-day")
                yield Button("Today", id="today", variant="primary")
                yield Button("Next Day >", id="next-day")
                yield Button("Sync Calendar", id="sync-btn")
            yield Static("## Events", classes="section-title")
            yield ListView(id="events-list", classes="fill")

    def on_mount(self) -> None:
        """Handle screen mount."""
        self.refresh_display()

    def refresh_display(self) -> None:
        """Refresh the calendar display."""
        # Update date display
        date_widget = self.query_one("#date-display", Static)
        date_str = self.current_date.strftime("%A, %B %d, %Y")
        date_widget.update(f"**{date_str}**")

        # Update events list
        events = self._event_data_manager.get_events_for_day(self.current_date)
        list_view = self.query_one("#events-list", ListView)
        list_view.clear()

        if not events:
            list_view.append(ListItem(Static("No events for this day")))
            return

        for event in events:
            start_str = event.start_time.strftime("%H:%M")
            end_str = event.end_time.strftime("%H:%M")
            label = f"{start_str} - {end_str}: {event.title}"

            if event.location:
                label += f"\n  Location: {event.location}"

            item = ListItem(Static(label))
            item.event_id = event.id
            list_view.append(item)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        """Handle event selection."""
        if hasattr(event.item, "event_id"):
            self.app.push_screen(EventDetailScreen(event.item.event_id))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "prev-day":
            self.action_prev_day()
        elif event.button.id == "next-day":
            self.action_next_day()
        elif event.button.id == "today":
            self.current_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            self.refresh_display()
        elif event.button.id == "sync-btn":
            self.action_sync()

    def action_prev_day(self) -> None:
        """Go to previous day."""
        self.current_date -= timedelta(days=1)
        self.refresh_display()

    def action_next_day(self) -> None:
        """Go to next day."""
        self.current_date += timedelta(days=1)
        self.refresh_display()

    def action_sync(self) -> None:
        """Sync calendar from sources."""
        config = get_config()
        sources = config.get("calendar.ical_sources", [])

        if not sources:
            self.notify("No calendar sources configured", severity="warning")
            return

        try:
            count = sync_all_sources(sources)
            self.notify(f"Synced {count} events")
            self.refresh_display()
        except Exception as e:
            self.notify(f"Sync failed: {e}", severity="error")

    def action_refresh(self) -> None:
        """Refresh the display."""
        self.refresh_display()
        self.notify("Calendar refreshed")


class EventDetailScreen(Screen):
    """Event detail screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("n", "add_note", "Add Note"),
    ]

    def __init__(self, event_id: int):
        """Initialize screen."""
        super().__init__()
        self._event_data_id = event_id
        self._event_data = None

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Event Details", classes="title")
            yield Static("", id="event-details")
            with Horizontal(classes="buttons-container"):
                yield Button("Add Note", id="add-note-btn", variant="primary")
                yield Button("View Notes", id="view-notes-btn")

    def on_mount(self) -> None:
        """Handle screen mount."""
        self.refresh_details()

    def refresh_details(self) -> None:
        """Refresh event details."""
        # Get event by ID
        from jas.database.connection import get_db

        db = get_db()
        row = db.fetch_one("SELECT * FROM calendar_events WHERE id = ?", (self._event_data_id,))

        if not row:
            self.notify("Event not found", severity="error")
            self.app.pop_screen()
            return

        self._event_data = CalendarEvent.from_row(row)
        details_widget = self.query_one("#event-details", Static)

        lines = [
            f"**Title:** {self._event_data.title}",
            f"**Start:** {self._event_data.start_time.strftime('%Y-%m-%d %H:%M')}",
            f"**End:** {self._event_data.end_time.strftime('%Y-%m-%d %H:%M')}",
            "",
        ]

        if self._event_data.location:
            lines.append(f"**Location:** {self._event_data.location}")
            lines.append("")

        if self._event_data.description:
            lines.append(f"**Description:**\n{self._event_data.description}")
            lines.append("")

        # Show notes count
        notes = NotesManager().list_notes("calendar", self._event_data.event_uid)
        if notes:
            lines.append(f"**Notes:** {len(notes)} note(s)")

        details_widget.update("\n".join(lines))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "add-note-btn":
            self.action_add_note()
        elif event.button.id == "view-notes-btn":
            self.view_notes()

    def action_add_note(self) -> None:
        """Add a note to the event."""
        notes_manager = NotesManager()
        note = notes_manager.create_note(
            title=f"Note for {self._event_data.title}",
            entity_type="calendar",
            entity_id=self._event_data.event_uid,
        )
        notes_manager.open_in_editor(note)
        self.notify("Note created")

    def view_notes(self) -> None:
        """View all notes for this event."""
        notes = NotesManager().list_notes("calendar", self._event_data.event_uid)
        if not notes:
            self.notify("No notes for this event")
        else:
            self.notify(f"Found {len(notes)} note(s)")

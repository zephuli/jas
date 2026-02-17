"""Time manager screen."""

from datetime import datetime

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, ListView, ListItem, Static, TextArea

from jas.time_manager.notifier import NotificationManager
from jas.time_manager.scheduler import Scheduler


class TimeManagerScreen(Screen):
    """Time manager screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("r", "get_recommendation", "Get Recommendation"),
        Binding("s", "start_session", "Start Session"),
        Binding("c", "complete_session", "Complete Session"),
    ]

    def __init__(self):
        """Initialize screen."""
        super().__init__()
        self.scheduler = Scheduler()
        self.notifier = NotificationManager()
        self.current_recommendation = None

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Time Manager", classes="title")

            with Horizontal():
                with Vertical():
                    yield Static("## Current Session", classes="section-title")
                    yield Static("", id="current-session", classes="info-panel")

                with Vertical():
                    yield Static("## Recommendation", classes="section-title")
                    yield Static("", id="recommendation", classes="info-panel")

            with Horizontal(classes="buttons-container"):
                yield Button("Get Recommendation", id="recommend-btn", variant="primary")
                yield Button("Start Session", id="start-btn", variant="success")
                yield Button("Complete Session", id="complete-btn", variant="warning")

            yield Static("## Session History", classes="section-title")
            yield ListView(id="history-list", classes="fill")

    def on_mount(self) -> None:
        """Handle screen mount."""
        self.set_interval(1.0, self.update_display)
        self.refresh_data()

    def update_display(self) -> None:
        """Update the display with current information."""
        self.update_current_session()
        self.check_notifications()

    def refresh_data(self) -> None:
        """Refresh all data."""
        self.update_current_session()
        self.update_recommendation()
        self.update_history()

    def update_current_session(self) -> None:
        """Update current session display."""
        widget = self.query_one("#current-session", Static)
        active_session = self.scheduler.get_active_session()

        if not active_session:
            widget.update("No active session\n\nClick 'Get Recommendation' to see what to work on next")
            return

        progress = self.scheduler.get_session_progress(active_session)

        lines = [
            f"**Type:** {active_session.session_type}",
            f"**Started:** {active_session.start_time.strftime('%H:%M')}",
            f"**Duration:** {active_session.duration_minutes} minutes",
            "",
            f"**Elapsed:** {progress['elapsed_minutes']} min",
            f"**Remaining:** {progress['remaining_minutes']} min",
            f"**Progress:** {progress['percentage']}%",
        ]

        if progress["is_overtime"]:
            lines.append("\n[bold red]OVERTIME![/bold red]")

        widget.update("\n".join(lines))

    def update_recommendation(self) -> None:
        """Update recommendation display."""
        widget = self.query_one("#recommendation", Static)

        if not self.current_recommendation:
            widget.update("Click 'Get Recommendation' to see\nwhat you should work on next")
            return

        rec = self.current_recommendation

        lines = [
            f"**{rec.title}**",
            "",
            f"Reason: {rec.priority_reason}",
            f"Duration: {rec.duration_minutes} minutes",
            "",
            f"{rec.description}",
        ]

        widget.update("\n".join(lines))

    def update_history(self) -> None:
        """Update session history."""
        from jas.database.models import TimeSession

        list_view = self.query_one("#history-list", ListView)
        list_view.clear()

        sessions = TimeSession.get_recent(limit=10)

        for session in sessions:
            status = "✓" if session.completed else "⏳"
            start_str = session.start_time.strftime("%m/%d %H:%M")
            label = f"{status} {start_str} - {session.session_type}"

            if session.entity_id:
                label += f" (ID: {session.entity_id})"

            item = ListItem(Static(label))
            item.session_id = session.id
            list_view.append(item)

        if not sessions:
            list_view.append(ListItem(Static("No session history")))

    def check_notifications(self) -> None:
        """Check and send notifications."""
        self.notifier.check_and_notify(self.scheduler)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "recommend-btn":
            self.action_get_recommendation()
        elif event.button.id == "start-btn":
            self.action_start_session()
        elif event.button.id == "complete-btn":
            self.action_complete_session()

    def action_get_recommendation(self) -> None:
        """Get work recommendation."""
        self.current_recommendation = self.scheduler.get_recommendation()
        self.update_recommendation()
        self.notify("Recommendation updated")

    def action_start_session(self) -> None:
        """Start a new session."""
        # Check if there's already an active session
        active_session = self.scheduler.get_active_session()
        if active_session:
            self.notify("Complete current session first", severity="warning")
            return

        # Get recommendation if not already set
        if not self.current_recommendation:
            self.current_recommendation = self.scheduler.get_recommendation()

        # Start session
        session = self.scheduler.start_session(self.current_recommendation)
        self.notify(f"Started {session.session_type} session")
        self.refresh_data()

    def action_complete_session(self) -> None:
        """Complete the current session."""
        active_session = self.scheduler.get_active_session()
        if not active_session:
            self.notify("No active session", severity="warning")
            return

        # Show notes input screen
        self.app.push_screen(SessionNotesScreen(active_session))

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        """Handle history selection."""
        if hasattr(event.item, "session_id"):
            self.app.push_screen(SessionDetailScreen(event.item.session_id))


class SessionNotesScreen(Screen):
    """Screen for entering session notes."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Cancel"),
        Binding("ctrl+s", "save", "Save"),
    ]

    def __init__(self, session):
        """Initialize screen."""
        super().__init__()
        self._session_data = session
        self.scheduler = Scheduler()

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Complete Session", classes="title")
            yield Static(
                f"Session: {self._session_data.session_type}\nDuration: {self._session_data.duration_minutes} min"
            )
            yield Static("\nAdd notes about this session (optional):")
            yield TextArea(id="notes-input")
            with Horizontal(classes="buttons-container"):
                yield Button("Save & Complete", id="save-btn", variant="primary")
                yield Button("Cancel", id="cancel-btn")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "save-btn":
            self.action_save()
        elif event.button.id == "cancel-btn":
            self.app.pop_screen()

    def action_save(self) -> None:
        """Save notes and complete session."""
        notes = self.query_one("#notes-input", TextArea).text
        self.scheduler.complete_session(self._session_data, notes if notes else None)
        self.notify("Session completed!")
        self.app.pop_screen()


class SessionDetailScreen(Screen):
    """Screen showing session details."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
    ]

    def __init__(self, session_id: int):
        """Initialize screen."""
        super().__init__()
        self._session_data_id = session_id

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Session Details", classes="title")
            yield Static("", id="session-details")
            with Horizontal(classes="buttons-container"):
                yield Button("Back", id="back-btn")

    def on_mount(self) -> None:
        """Handle screen mount."""
        from jas.database.models import TimeSession

        session = TimeSession.get_by_id(self._session_data_id)
        if not session:
            self.notify("Session not found", severity="error")
            self.app.pop_screen()
            return

        widget = self.query_one("#session-details", Static)

        lines = [
            f"**Type:** {session.session_type}",
            f"**Started:** {session.start_time.strftime('%Y-%m-%d %H:%M')}",
        ]

        if session.end_time:
            lines.append(f"**Ended:** {session.end_time.strftime('%Y-%m-%d %H:%M')}")
            duration = (session.end_time - session.start_time).total_seconds() / 60
            lines.append(f"**Actual Duration:** {int(duration)} minutes")

        lines.append(f"**Planned Duration:** {session.duration_minutes} minutes")
        lines.append(f"**Status:** {'Completed' if session.completed else 'In Progress'}")

        if session.entity_id:
            lines.append(f"**Entity ID:** {session.entity_id}")

        if session.notes:
            lines.append(f"\n**Notes:**\n{session.notes}")

        widget.update("\n".join(lines))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "back-btn":
            self.app.pop_screen()

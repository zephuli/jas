"""Simplified dashboard screen."""

from datetime import datetime, timedelta

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Static

from jas.database.models import CalendarEvent, Epic, Task
from jas.time_manager.scheduler import Scheduler


class DashboardScreen(Screen):
    """Simplified dashboard - overview and quick access."""

    CSS = """
    .dashboard-hero {
        border: heavy $primary;
        padding: 3;
        margin: 2 0;
        background: $panel;
        text-align: center;
    }

    .hero-title {
        text-style: bold;
        color: $accent;
        text-align: center;
        padding: 1 0;
    }

    .stats-grid {
        height: auto;
        margin: 1 0;
    }

    .stat-box {
        border: solid $primary;
        padding: 2;
        margin: 0 1;
        width: 1fr;
    }

    .stat-number {
        text-style: bold;
        color: $success;
        text-align: center;
        padding: 1 0;
    }

    .stat-label {
        text-align: center;
        color: $text-muted;
    }
    """

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("f", "focus_mode", "Focus Mode", key_display="f"),
        Binding("r", "refresh", "Refresh", key_display="r"),
    ]

    def compose(self) -> ComposeResult:
        """Compose the dashboard."""
        with Vertical(classes="container"):
            yield Static("📊 Dashboard", classes="title")

            # Hero section - current recommendation
            with Container(classes="dashboard-hero"):
                yield Static("", id="hero-content")
                yield Button("→ Enter Focus Mode", id="focus-btn", variant="success")

            # Quick stats
            with Horizontal(classes="stats-grid"):
                with Vertical(classes="stat-box"):
                    yield Static("", id="stat-p0", classes="stat-number")
                    yield Static("P0 Tasks", classes="stat-label")

                with Vertical(classes="stat-box"):
                    yield Static("", id="stat-epics", classes="stat-number")
                    yield Static("Active Epics", classes="stat-label")

                with Vertical(classes="stat-box"):
                    yield Static("", id="stat-meetings", classes="stat-number")
                    yield Static("Today's Meetings", classes="stat-label")

                with Vertical(classes="stat-box"):
                    yield Static("", id="stat-done", classes="stat-number")
                    yield Static("Done Today", classes="stat-label")

            # Quick navigation
            with Horizontal(classes="buttons-container"):
                yield Button("Tasks", id="tasks-btn")
                yield Button("Epics", id="epics-btn")
                yield Button("Calendar", id="calendar-btn")

    def on_mount(self) -> None:
        """Handle screen mount."""
        self.refresh_data()
        self.set_interval(60.0, self.refresh_data)  # Refresh every minute

    def refresh_data(self) -> None:
        """Refresh dashboard data."""
        self.update_hero()
        self.update_stats()

    def update_hero(self) -> None:
        """Update hero section with current recommendation."""
        scheduler = Scheduler()
        rec = scheduler.get_recommendation()

        hero_widget = self.query_one("#hero-content", Static)

        if not rec:
            hero_widget.update("✅ All caught up!\n\nNo urgent work right now.")
            return

        type_icons = {
            "meeting": "📅",
            "task": "📋",
            "epic": "🎯",
            "break": "☕",
        }

        icon = type_icons.get(rec.session_type, "📌")
        content = f"{icon} {rec.title}\n\n{rec.priority_reason}\n{rec.duration_minutes} min"

        hero_widget.update(content)

    def update_stats(self) -> None:
        """Update statistics."""
        # P0 tasks
        p0_tasks = Task.get_all(priority=0, status="todo")
        p0_in_progress = Task.get_all(priority=0, status="in_progress")
        total_p0 = len(p0_tasks) + len(p0_in_progress)
        self.query_one("#stat-p0", Static).update(str(total_p0))

        # Active epics
        active_epics = Epic.get_all(status="active")
        self.query_one("#stat-epics", Static).update(str(len(active_epics)))

        # Today's meetings
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        meetings = CalendarEvent.get_upcoming(today_start, today_end)
        self.query_one("#stat-meetings", Static).update(str(len(meetings)))

        # Completed today
        today_completed = Task.get_all(status="done")
        today_count = len([
            t for t in today_completed
            if t.completed_at and t.completed_at >= today_start
        ])
        self.query_one("#stat-done", Static).update(str(today_count))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "focus-btn":
            self.action_focus_mode()
        elif event.button.id == "tasks-btn":
            self.app.action_show_tasks()
        elif event.button.id == "epics-btn":
            self.app.action_show_epics()
        elif event.button.id == "calendar-btn":
            self.app.action_show_calendar()

    def action_focus_mode(self) -> None:
        """Enter focus mode."""
        self.app.action_show_focus()

    def action_refresh(self) -> None:
        """Refresh dashboard."""
        self.refresh_data()
        self.notify("Dashboard refreshed")

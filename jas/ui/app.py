"""Main Textual application."""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header

from jas.database.schema import get_schema_version, initialize_database


class JasApp(App):
    """JAS TUI Application."""

    CSS_PATH = "styles.tcss"

    BINDINGS = [
        Binding("f", "show_focus", "Focus", key_display="f"),
        Binding("d", "show_dashboard", "Dashboard", key_display="d"),
        Binding("e", "show_epics", "Epics", key_display="e"),
        Binding("t", "show_tasks", "Tasks", key_display="t"),
        Binding("c", "show_calendar", "Calendar", key_display="c"),
        Binding("m", "show_time_manager", "Time Manager", key_display="m"),
        Binding("q", "quit", "Quit", key_display="q"),
    ]

    def __init__(self):
        """Initialize the application."""
        super().__init__()
        self.title = "JAS - Personal Productivity System"

        # Ensure database is initialized
        schema_version = get_schema_version()
        if schema_version == 0:
            initialize_database()

    def compose(self) -> ComposeResult:
        """Compose the UI."""
        yield Header()
        yield Footer()

    def on_mount(self) -> None:
        """Handle app mount."""
        self.action_show_focus()

    def action_show_focus(self) -> None:
        """Show focus mode screen."""
        from jas.ui.screens.focus import FocusScreen

        self.push_screen(FocusScreen())

    def action_show_dashboard(self) -> None:
        """Show dashboard screen."""
        from jas.ui.screens.dashboard import DashboardScreen

        self.push_screen(DashboardScreen())

    def action_show_epics(self) -> None:
        """Show epics screen."""
        from jas.ui.screens.epics import EpicsListScreen

        self.push_screen(EpicsListScreen())

    def action_show_tasks(self) -> None:
        """Show tasks screen."""
        from jas.ui.screens.tasks import TasksListScreen

        self.push_screen(TasksListScreen())

    def action_show_calendar(self) -> None:
        """Show calendar screen."""
        from jas.ui.screens.calendar import CalendarScreen

        self.push_screen(CalendarScreen())

    def action_show_time_manager(self) -> None:
        """Show time manager screen."""
        from jas.ui.screens.time_manager import TimeManagerScreen

        self.push_screen(TimeManagerScreen())


def run_app():
    """Run the JAS application."""
    app = JasApp()
    app.run()

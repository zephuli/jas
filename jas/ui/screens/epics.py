"""Epic management screens."""

from typing import Callable

from textual import events
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, DataTable, Input, Label, Static, TextArea

from jas.database.models import Epic, Note
from jas.notes.manager import NotesManager


class EpicsListScreen(Screen):
    """Epics list screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("n", "new_epic", "New Epic"),
        Binding("r", "refresh", "Refresh"),
        Binding("f", "filter", "Filter"),
        Binding("g", "go_to_number", "Go to #"),
    ]

    def __init__(self):
        """Initialize screen."""
        super().__init__()
        self.filter_status = "active"
        self.display_index_map: dict[int, int] = {}

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Epics", classes="title")
            with Horizontal(classes="buttons-container"):
                yield Button("New Epic", id="new-epic", variant="primary")
                yield Button("All", id="filter-all")
                yield Button("Active", id="filter-active", variant="success")
                yield Button("Paused", id="filter-paused")
                yield Button("Completed", id="filter-completed")
                yield Button("Go to #", id="goto-number")
            table = DataTable(id="epics-table", classes="fill", zebra_stripes=True)
            table.cursor_type = "row"
            yield table

    def on_mount(self) -> None:
        """Handle screen mount."""
        table = self.query_one("#epics-table", DataTable)
        table.clear(columns=True)
        table.add_column("#", width=4)
        table.add_column("Title", key="title", width=40)
        table.add_column("Status", width=12)
        table.add_column("Goal", key="goal", width=40)
        self.refresh_list()

    def on_screen_resume(self) -> None:
        """Handle screen resume (when returning from child screens)."""
        self.refresh_list()

    def refresh_list(self) -> None:
        """Refresh the epics list."""
        table = self.query_one("#epics-table", DataTable)
        table.clear(columns=False)
        self.display_index_map = {}

        if self.filter_status == "all":
            epics = Epic.get_all()
        else:
            epics = Epic.get_all(status=self.filter_status)

        if not epics:
            table.add_row("—", "No epics found", "", "")
            return

        for idx, epic in enumerate(epics):
            display_index = idx + 1
            self.display_index_map[display_index] = epic.id

            goal = epic.current_goal[:80] if epic.current_goal else "-"

            table.add_row(
                str(display_index),
                epic.title[:80],
                epic.status.upper(),
                goal,
                key=epic.id,
            )

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Open epic detail when row selected."""
        epic_id = event.row_key
        if isinstance(epic_id, int):
            self.app.push_screen(EpicDetailScreen(epic_id))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "new-epic":
            self.action_new_epic()
        elif event.button.id == "filter-all":
            self.filter_status = "all"
            self.refresh_list()
        elif event.button.id == "filter-active":
            self.filter_status = "active"
            self.refresh_list()
        elif event.button.id == "filter-paused":
            self.filter_status = "paused"
            self.refresh_list()
        elif event.button.id == "filter-completed":
            self.filter_status = "completed"
            self.refresh_list()
        elif event.button.id == "goto-number":
            self.action_go_to_number()

    def action_new_epic(self) -> None:
        """Create a new epic."""
        self.app.push_screen(EpicEditScreen())

    def action_refresh(self) -> None:
        """Refresh the list."""
        self.refresh_list()
        self.notify("List refreshed")

    def action_filter(self) -> None:
        """Cycle through filters."""
        filters = ["active", "paused", "completed", "all"]
        current_idx = filters.index(self.filter_status)
        self.filter_status = filters[(current_idx + 1) % len(filters)]
        self.refresh_list()
        self.notify(f"Filter: {self.filter_status}")

    def action_go_to_number(self) -> None:
        """Prompt for an epic number and navigate."""
        def handle_number(number: int) -> bool:
            epic_id = self.display_index_map.get(number)
            if not epic_id:
                self.notify(f"No epic #{number}", severity="warning")
                return False
            self.app.push_screen(EpicDetailScreen(epic_id))
            return True

        self.app.push_screen(NumberPromptScreen("Epic #", handle_number))

    def _go_to_number(self, number: int) -> None:
        """Navigate to an epic by list number."""
        if number <= 0:
            self.notify("Number must be positive", severity="warning")
            return

        epic_id = self.display_index_map.get(number)
        if not epic_id:
            self.notify(f"No epic #{number}", severity="warning")
            return

        self.app.push_screen(EpicDetailScreen(epic_id))

    def on_key(self, event: events.Key) -> None:
        """Handle numeric shortcuts to jump directly to epics."""
        if event.key is None:
            return

        if len(event.key) == 1 and event.key.isdigit():
            self._go_to_number(int(event.key))
            event.stop()


class EpicDetailScreen(Screen):
    """Epic detail screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("e", "edit", "Edit"),
        Binding("n", "add_note", "Add Note"),
        Binding("d", "delete", "Delete"),
        Binding("v", "view_notes", "View Notes"),
    ]

    def __init__(self, epic_id: int):
        """Initialize screen."""
        super().__init__()
        self._epic_data_id = epic_id
        self._epic_data = None

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Epic Details", classes="title")
            yield Static("", id="epic-details")
            with Horizontal(classes="buttons-container"):
                yield Button("Edit", id="edit-btn", variant="primary")
                yield Button("Add Note", id="add-note-btn")
                yield Button("View Notes", id="view-notes-btn")
                yield Button("Delete", id="delete-btn", variant="error")

    def on_mount(self) -> None:
        """Handle screen mount."""
        self.refresh_details()

    def on_screen_resume(self) -> None:
        """Handle screen resume (when returning from edit screen)."""
        self.refresh_details()

    def refresh_details(self) -> None:
        """Refresh epic details."""
        self._epic_data = Epic.get_by_id(self._epic_data_id)
        if not self._epic_data:
            self.notify("Epic not found", severity="error")
            self.app.pop_screen()
            return

        details_widget = self.query_one("#epic-details", Static)

        lines = [
            f"**Title:** {self._epic_data.title}",
            f"**Status:** {self._epic_data.status.upper()}",
            "",
        ]

        if self._epic_data.description:
            lines.append(f"**Description:**\n{self._epic_data.description}")
            lines.append("")

        if self._epic_data.current_goal:
            lines.append(f"**Current Goal:**\n{self._epic_data.current_goal}")
            lines.append("")

        if self._epic_data.created_at:
            lines.append(f"**Created:** {self._epic_data.created_at.strftime('%Y-%m-%d')}")

        details_widget.update("\n".join(lines))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "edit-btn":
            self.action_edit()
        elif event.button.id == "add-note-btn":
            self.action_add_note()
        elif event.button.id == "view-notes-btn":
            self.action_view_notes()
        elif event.button.id == "delete-btn":
            self.action_delete()

    def action_edit(self) -> None:
        """Edit epic."""
        self.app.push_screen(EpicEditScreen(self._epic_data_id))

    def action_add_note(self) -> None:
        """Add a note to the epic."""
        notes_manager = NotesManager()
        note = notes_manager.create_note(
            title=f"Note for {self._epic_data.title}",
            entity_type="epic",
            entity_id=str(self._epic_data_id),
        )
        notes_manager.open_in_editor(note)
        self.notify("Note created")

    def action_view_notes(self) -> None:
        """View all notes for this epic."""
        self.app.push_screen(EpicNotesScreen(self._epic_data_id))

    def action_delete(self) -> None:
        """Delete epic."""
        if self._epic_data:
            self._epic_data.delete()
            self.notify("Epic deleted")
            self.app.pop_screen()


class EpicEditScreen(Screen):
    """Epic edit/create screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Cancel"),
        Binding("ctrl+s", "save", "Save"),
    ]

    def __init__(self, epic_id: int | None = None):
        """Initialize screen."""
        super().__init__()
        self._epic_data_id = epic_id
        self._epic_data = None

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            if self._epic_data_id:
                yield Static("# Edit Epic", classes="title")
            else:
                yield Static("# New Epic", classes="title")

            yield Label("Title:")
            yield Input(id="title-input", placeholder="Epic title")

            yield Label("Description:")
            yield TextArea(id="description-input")

            yield Label("Current Goal:")
            yield Input(id="goal-input", placeholder="Current goal")

            yield Label("Status:")
            with Horizontal(classes="buttons-container"):
                yield Button("Active", id="status-active", variant="success")
                yield Button("Paused", id="status-paused")
                yield Button("Completed", id="status-completed")
                yield Button("Archived", id="status-archived")

            yield Static("", id="selected-status")

            with Horizontal(classes="buttons-container"):
                yield Button("Save", id="save-btn", variant="primary")
                yield Button("Cancel", id="cancel-btn")

    def on_mount(self) -> None:
        """Handle screen mount."""
        if self._epic_data_id:
            self._epic_data = Epic.get_by_id(self._epic_data_id)
            if self._epic_data:
                self.query_one("#title-input", Input).value = self._epic_data.title
                self.query_one("#description-input", TextArea).text = self._epic_data.description or ""
                self.query_one("#goal-input", Input).value = self._epic_data.current_goal or ""
                self.selected_status = self._epic_data.status
            else:
                self.notify("Epic not found", severity="error")
                self.app.pop_screen()
                return
        else:
            self._epic_data = Epic()
            self.selected_status = "active"

        self.update_status_display()

    def update_status_display(self) -> None:
        """Update status display."""
        self.query_one("#selected-status", Static).update(
            f"Selected status: {self.selected_status.upper()}"
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "save-btn":
            self.action_save()
        elif event.button.id == "cancel-btn":
            self.app.pop_screen()
        elif event.button.id.startswith("status-"):
            self.selected_status = event.button.id.replace("status-", "")
            self.update_status_display()

    def action_save(self) -> None:
        """Save the epic."""
        title = self.query_one("#title-input", Input).value
        description = self.query_one("#description-input", TextArea).text
        goal = self.query_one("#goal-input", Input).value

        if not title:
            self.notify("Title is required", severity="error")
            return

        self._epic_data.title = title
        self._epic_data.description = description if description else None
        self._epic_data.current_goal = goal if goal else None
        self._epic_data.status = self.selected_status

        self._epic_data.save()
        self.notify("Epic saved successfully")
        self.app.pop_screen()


class NumberPromptScreen(Screen):
    """Simple prompt for entering a list index."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("enter", "submit", "Go"),
    ]

    def __init__(self, label: str, on_submit: Callable[[int], bool]):
        """Initialize prompt."""
        super().__init__()
        self._label = label
        self._on_submit = on_submit

    def compose(self) -> ComposeResult:
        """Compose the prompt UI."""
        with Vertical(classes="container"):
            yield Static(f"Go to {self._label}", classes="title")
            yield Input(id="number-input", placeholder=f"Enter {self._label} (e.g., 3)")
            with Horizontal(classes="buttons-container"):
                yield Button("Go", id="go-btn", variant="primary")
                yield Button("Cancel", id="cancel-btn")

    def on_mount(self) -> None:
        """Focus input."""
        self.query_one("#number-input", Input).focus()

    def handle_submit(self) -> None:
        """Validate and submit."""
        value = self.query_one("#number-input", Input).value.strip()
        if not value.isdigit():
            self.notify("Enter a number", severity="warning")
            return

        number = int(value)
        success = self._on_submit(number)
        if success:
            self.app.pop_screen()

    def action_submit(self) -> None:
        """Submit via binding."""
        self.handle_submit()

    def action_cancel(self) -> None:
        """Cancel prompt."""
        self.app.pop_screen()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle buttons."""
        if event.button.id == "go-btn":
            self.handle_submit()
        elif event.button.id == "cancel-btn":
            self.action_cancel()


class EpicNotesScreen(Screen):
    """Screen to show notes for an epic."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("enter", "open_selected", "Open"),
    ]

    def __init__(self, epic_id: int):
        """Initialize screen."""
        super().__init__()
        self.epic_id = epic_id
        self._note_map: dict[str, Note] = {}
        self._selected_key: str | None = None

    def compose(self) -> ComposeResult:
        """Compose notes UI."""
        with Vertical(classes="container"):
            yield Static("# Epic Notes", classes="title")
            yield Static("Select a note to open in your editor.")
            yield DataTable(id="notes-table", classes="fill")
            with Horizontal(classes="buttons-container"):
                yield Button("Open", id="open-btn", variant="primary")
                yield Button("Close", id="close-btn")

    def on_mount(self) -> None:
        """Populate notes table."""
        table = self.query_one("#notes-table", DataTable)
        table.clear(columns=True)
        table.cursor_type = "row"
        table.add_column("#", width=4)
        table.add_column("Title", key="title", width=60)
        table.add_column("Created", key="created", width=24)

        notes = NotesManager().list_notes("epic", str(self.epic_id))
        self._note_map.clear()

        if not notes:
            table.add_row("—", "No notes for this epic", "", key="empty")
            return

        for idx, note in enumerate(notes, start=1):
            created = note.created_at.strftime("%Y-%m-%d %H:%M") if note.created_at else "-"
            row_key = note.file_path
            table.add_row(str(idx), note.title, created, key=row_key)
            self._note_map[row_key] = note

    def _open_note(self, note_id: int | str | None) -> None:
        """Open note in editor."""
        if note_id is None or note_id == "empty":
            return

        note = self._note_map.get(note_id)
        if not note:
            self.notify("Note not found", severity="error")
            return

        manager = NotesManager()
        opened = manager.open_in_editor(note)
        if not opened:
            from jas.ui.screens.note_viewer import NoteViewScreen

            self.app.push_screen(NoteViewScreen(note))

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Open note on row select."""
        self._selected_key = event.row_key if isinstance(event.row_key, str) else None
        self._open_note(event.row_key)

    def action_open_selected(self) -> None:
        """Open currently selected note."""
        if not self._selected_key:
            self.notify("Select a note first", severity="warning")
            return
        self._open_note(self._selected_key)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle buttons."""
        if event.button.id == "open-btn":
            self.action_open_selected()
        elif event.button.id == "close-btn":
            self.app.pop_screen()

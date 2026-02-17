"""Task management screens."""

from datetime import datetime
from typing import Callable

from rich.table import Table
from textual import events
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, DataTable, Input, Label, Select, Static, TextArea

from jas.database.models import Epic, Note, Task
from jas.notes.manager import NotesManager


class TasksListScreen(Screen):
    """Tasks list screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("n", "new_task", "New Task"),
        Binding("r", "refresh", "Refresh"),
        Binding("g", "go_to_number", "Go to #"),
    ]

    def __init__(self):
        """Initialize screen."""
        super().__init__()
        self.filter_status = "todo"
        self.display_index_map: dict[int, int] = {}

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Tasks", classes="title")
            with Horizontal(classes="buttons-container"):
                yield Button("New Task", id="new-task", variant="primary")
                yield Button("Todo", id="filter-todo", variant="success")
                yield Button("In Progress", id="filter-in_progress")
                yield Button("Done", id="filter-done")
                yield Button("All", id="filter-all")
                yield Button("Go to #", id="goto-number")
            table = DataTable(id="tasks-table", classes="fill", zebra_stripes=True)
            table.cursor_type = "row"
            yield table

    def on_mount(self) -> None:
        """Handle screen mount."""
        table = self.query_one("#tasks-table", DataTable)
        table.clear(columns=True)
        table.add_column("#", width=4)
        table.add_column("Title", key="title", width=40)
        table.add_column("Priority", width=8)
        table.add_column("Status", width=12)
        table.add_column("Epic", key="epic", width=30)
        self.refresh_list()

    def on_screen_resume(self) -> None:
        """Handle screen resume (when returning from child screens)."""
        self.refresh_list()

    def refresh_list(self) -> None:
        """Refresh the tasks list."""
        table = self.query_one("#tasks-table", DataTable)
        table.clear(columns=False)
        self.display_index_map = {}

        if self.filter_status == "all":
            tasks = Task.get_all()
        else:
            tasks = Task.get_all(status=self.filter_status)

        if not tasks:
            table.add_row("—", "No tasks found", "", "", "")
            return

        # Sort by priority then created_at if available
        tasks_sorted = sorted(tasks, key=lambda t: (t.priority, t.created_at or datetime.min))

        for idx, task in enumerate(tasks_sorted):
            display_index = idx + 1
            self.display_index_map[display_index] = task.id

            epic_title = "-"
            if task.epic_id:
                epic = Epic.get_by_id(task.epic_id)
                if epic:
                    epic_title = epic.title[:40]

            table.add_row(
                str(display_index),
                task.title[:80],
                f"P{task.priority}",
                task.status.upper(),
                epic_title,
                key=task.id,
            )

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Open task detail when a row is selected."""
        task_id = event.row_key
        if isinstance(task_id, int):
            self.app.push_screen(TaskDetailScreen(task_id))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "new-task":
            self.action_new_task()
        elif event.button.id == "filter-all":
            self.filter_status = "all"
            self.refresh_list()
        elif event.button.id == "filter-todo":
            self.filter_status = "todo"
            self.refresh_list()
        elif event.button.id == "filter-in_progress":
            self.filter_status = "in_progress"
            self.refresh_list()
        elif event.button.id == "filter-done":
            self.filter_status = "done"
            self.refresh_list()
        elif event.button.id == "goto-number":
            self.action_go_to_number()

    def action_new_task(self) -> None:
        """Create a new task."""
        self.app.push_screen(TaskEditScreen())

    def action_refresh(self) -> None:
        """Refresh the list."""
        self.refresh_list()
        self.notify("List refreshed")

    def _go_to_number(self, number: int) -> None:
        """Navigate to a task by list number."""
        if number <= 0:
            self.notify("Number must be positive", severity="warning")
            return

        task_id = self.display_index_map.get(number)
        if not task_id:
            self.notify(f"No task #{number}", severity="warning")
            return

        self.app.push_screen(TaskDetailScreen(task_id))

    def action_go_to_number(self) -> None:
        """Prompt for a task number and navigate."""
        def handle_number(number: int) -> bool:
            task_id = self.display_index_map.get(number)
            if not task_id:
                self.notify(f"No task #{number}", severity="warning")
                return False
            self.app.push_screen(TaskDetailScreen(task_id))
            return True

        self.app.push_screen(NumberPromptScreen("Task #", handle_number))

    def on_key(self, event: events.Key) -> None:
        """Handle numeric shortcuts to jump directly to tasks."""
        if event.key is None:
            return

        if len(event.key) == 1 and event.key.isdigit():
            self._go_to_number(int(event.key))
            event.stop()


class TaskDetailScreen(Screen):
    """Task detail screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("e", "edit", "Edit"),
        Binding("n", "add_note", "Add Note"),
        Binding("d", "delete", "Delete"),
        Binding("s", "cycle_status", "Change Status"),
        Binding("v", "view_notes", "View Notes"),
    ]

    def __init__(self, task_id: int):
        """Initialize screen."""
        super().__init__()
        self._task_data_id = task_id
        self._task_data = None

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            yield Static("# Task Details", classes="title")
            yield Static("", id="task-details")
            with Horizontal(classes="buttons-container"):
                yield Button("Edit", id="edit-btn", variant="primary")
                yield Button("Change Status", id="status-btn")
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
        """Refresh task details."""
        self._task_data = Task.get_by_id(self._task_data_id)
        if not self._task_data:
            self.notify("Task not found", severity="error")
            self.app.pop_screen()
            return

        details_widget = self.query_one("#task-details", Static)

        # Color code priorities
        priority_colors = {0: "red", 1: "yellow", 2: "cyan", 3: "white"}
        priority_color = priority_colors.get(self._task_data.priority, "white")
        priority_value = f"[{priority_color}]P{self._task_data.priority}[/{priority_color}]"

        table = Table(show_header=False, box=None, padding=(0, 1))
        add = table.add_row

        add("[bold]Title[/bold]", self._task_data.title)
        add("[bold]Priority[/bold]", priority_value)
        add("[bold]Status[/bold]", self._task_data.status.upper())

        if self._task_data.epic_id:
            epic = Epic.get_by_id(self._task_data.epic_id)
            if epic:
                add("[bold]Epic[/bold]", epic.title)

        if self._task_data.created_at:
            add("[bold]Created[/bold]", self._task_data.created_at.strftime("%Y-%m-%d %H:%M"))

        if self._task_data.completed_at:
            add("[bold]Completed[/bold]", self._task_data.completed_at.strftime("%Y-%m-%d %H:%M"))

        if self._task_data.description:
            add("[bold]Description[/bold]", self._task_data.description)

        details_widget.update(table)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "edit-btn":
            self.action_edit()
        elif event.button.id == "status-btn":
            self.action_cycle_status()
        elif event.button.id == "add-note-btn":
            self.action_add_note()
        elif event.button.id == "view-notes-btn":
            self.action_view_notes()
        elif event.button.id == "delete-btn":
            self.action_delete()

    def action_edit(self) -> None:
        """Edit task."""
        self.app.push_screen(TaskEditScreen(self._task_data_id))

    def action_cycle_status(self) -> None:
        """Cycle through task statuses."""
        statuses = ["todo", "in_progress", "blocked", "done", "cancelled"]
        current_idx = statuses.index(self._task_data.status)
        new_status = statuses[(current_idx + 1) % len(statuses)]

        self._task_data.status = new_status
        if new_status == "done" and not self._task_data.completed_at:
            self._task_data.completed_at = datetime.now()

        self._task_data.save()
        self.notify(f"Status changed to: {new_status}")
        self.refresh_details()

    def action_add_note(self) -> None:
        """Add a note to the task."""
        notes_manager = NotesManager()
        note = notes_manager.create_note(
            title=f"Note for {self._task_data.title}",
            entity_type="task",
            entity_id=str(self._task_data_id),
        )
        notes_manager.open_in_editor(note)
        self.notify("Note created")

    def action_delete(self) -> None:
        """Delete task."""
        if self._task_data:
            self._task_data.delete()
            self.notify("Task deleted")
            self.app.pop_screen()

    def action_view_notes(self) -> None:
        """View notes for this task."""
        self.app.push_screen(TaskNotesScreen(self._task_data_id))


class TaskEditScreen(Screen):
    """Task edit/create screen."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Cancel"),
        Binding("ctrl+s", "save", "Save"),
    ]

    def __init__(self, task_id: int | None = None):
        """Initialize screen."""
        super().__init__()
        self._task_data_id = task_id
        self._task_data = None
        self.selected_priority = 1
        self.selected_status = "todo"

    def compose(self) -> ComposeResult:
        """Compose the screen."""
        with Vertical(classes="container"):
            if self._task_data_id:
                yield Static("# Edit Task", classes="title")
            else:
                yield Static("# New Task", classes="title")

            yield Label("Title:")
            yield Input(id="title-input", placeholder="Task title")

            yield Label("Description:")
            yield TextArea(id="description-input")

            yield Label("Priority:")
            with Horizontal(classes="buttons-container"):
                yield Button("P0", id="priority-0", variant="error")
                yield Button("P1", id="priority-1", variant="warning")
                yield Button("P2", id="priority-2")
                yield Button("P3", id="priority-3")

            yield Static("", id="selected-priority")

            yield Label("Status:")
            with Horizontal(classes="buttons-container"):
                yield Button("Todo", id="status-todo")
                yield Button("In Progress", id="status-in_progress")
                yield Button("Blocked", id="status-blocked")
                yield Button("Done", id="status-done")

            yield Static("", id="selected-status")

            with Horizontal(classes="buttons-container"):
                yield Button("Save", id="save-btn", variant="primary")
                yield Button("Cancel", id="cancel-btn")

    def on_mount(self) -> None:
        """Handle screen mount."""
        if self._task_data_id:
            self._task_data = Task.get_by_id(self._task_data_id)
            if self._task_data:
                self.query_one("#title-input", Input).value = self._task_data.title
                self.query_one("#description-input", TextArea).text = self._task_data.description or ""
                self.selected_priority = self._task_data.priority
                self.selected_status = self._task_data.status
            else:
                self.notify("Task not found", severity="error")
                self.app.pop_screen()
                return
        else:
            self._task_data = Task()

        self.update_displays()

    def update_displays(self) -> None:
        """Update priority and status displays."""
        self.query_one("#selected-priority", Static).update(
            f"Selected priority: P{self.selected_priority}"
        )
        self.query_one("#selected-status", Static).update(
            f"Selected status: {self.selected_status.upper()}"
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "save-btn":
            self.action_save()
        elif event.button.id == "cancel-btn":
            self.app.pop_screen()
        elif event.button.id.startswith("priority-"):
            self.selected_priority = int(event.button.id.replace("priority-", ""))
            self.update_displays()
        elif event.button.id.startswith("status-"):
            self.selected_status = event.button.id.replace("status-", "").replace("-", "_")
            self.update_displays()

    def action_save(self) -> None:
        """Save the task."""
        title = self.query_one("#title-input", Input).value
        description = self.query_one("#description-input", TextArea).text

        if not title:
            self.notify("Title is required", severity="error")
            return

        self._task_data.title = title
        self._task_data.description = description if description else None
        self._task_data.priority = self.selected_priority
        self._task_data.status = self.selected_status

        if self.selected_status == "done" and not self._task_data.completed_at:
            self._task_data.completed_at = datetime.now()

        self._task_data.save()
        self.notify("Task saved successfully")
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


class TaskNotesScreen(Screen):
    """Screen to show notes for a task."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
        Binding("enter", "open_selected", "Open"),
    ]

    def __init__(self, task_id: int):
        """Initialize screen."""
        super().__init__()
        self.task_id = task_id
        self._note_map: dict[str, Note] = {}
        self._selected_key: str | None = None

    def compose(self) -> ComposeResult:
        """Compose notes UI."""
        with Vertical(classes="container"):
            yield Static("# Task Notes", classes="title")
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

        notes = NotesManager().list_notes("task", str(self.task_id))
        self._note_map.clear()

        if not notes:
            table.add_row("—", "No notes for this task", "", key="empty")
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
            # Fall back to in-app viewer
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

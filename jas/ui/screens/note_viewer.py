"""Simple note viewer screen."""

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Static, TextArea

from jas.notes.manager import NotesManager
from jas.database.models import Note


class NoteViewScreen(Screen):
    """Display a note's content when an editor is unavailable."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back"),
    ]

    def __init__(self, note: Note):
        """Initialize viewer with a note instance."""
        super().__init__()
        self.note = note
        self._manager = NotesManager()

    def compose(self) -> ComposeResult:
        """Compose the viewer layout."""
        with Vertical(classes="container"):
            yield Static(f"# {self.note.title}", classes="title")
            yield Static(self._manager.get_note_path(self.note).as_posix())
            yield TextArea(id="note-content", read_only=True, classes="fill")
            yield Button("Close", id="close-btn")

    def on_mount(self) -> None:
        """Load note content into the text area."""
        content = self._manager.read_note(self.note)
        text_area = self.query_one("#note-content", TextArea)
        text_area.text = content

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle close button."""
        if event.button.id == "close-btn":
            self.app.pop_screen()

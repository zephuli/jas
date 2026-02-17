"""Notes file management."""

import os
import subprocess
from datetime import datetime
from pathlib import Path

from jas.config import get_config
from jas.database.models import Note


class NotesManager:
    """Manages note files and their associations."""

    def __init__(self, notes_dir: Path | None = None):
        """Initialize notes manager.

        Args:
            notes_dir: Notes directory path. Uses config default if not provided.
        """
        if notes_dir is None:
            config = get_config()
            notes_dir = config.notes_directory

        self.notes_dir = notes_dir

    def initialize_directories(self) -> None:
        """Create notes directory structure."""
        subdirs = [
            "epics",
            "tasks",
            "calendar",
            "standalone",
        ]

        self.notes_dir.mkdir(parents=True, exist_ok=True)

        for subdir in subdirs:
            (self.notes_dir / subdir).mkdir(exist_ok=True)

    def create_note(
        self,
        title: str,
        entity_type: str | None = None,
        entity_id: str | None = None,
        content: str = "",
    ) -> Note:
        """Create a new note.

        Args:
            title: Note title
            entity_type: Type of associated entity ('epic', 'task', 'calendar', or None)
            entity_id: ID of associated entity
            content: Initial note content

        Returns:
            Created Note object
        """
        # Ensure directories exist
        self.initialize_directories()

        # Generate filename
        timestamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
        safe_title = self._sanitize_filename(title)
        filename = f"{timestamp}-{safe_title}.md"

        # Determine file path based on entity type
        if entity_type == "epic" and entity_id:
            entity_dir = self.notes_dir / "epics" / entity_id / "notes"
            entity_dir.mkdir(parents=True, exist_ok=True)
            file_path = entity_dir / filename
        elif entity_type == "task" and entity_id:
            entity_dir = self.notes_dir / "tasks" / entity_id
            entity_dir.mkdir(parents=True, exist_ok=True)
            file_path = entity_dir / filename
        elif entity_type == "calendar" and entity_id:
            entity_dir = self.notes_dir / "calendar" / entity_id
            entity_dir.mkdir(parents=True, exist_ok=True)
            file_path = entity_dir / "notes.md"
        else:
            file_path = self.notes_dir / "standalone" / filename

        # Avoid collisions with unique file_path constraint
        counter = 1
        while file_path.exists():
            filename = f"{timestamp}-{safe_title}-{counter}.md"
            file_path = file_path.with_name(filename)
            counter += 1

        # Create initial content
        if not content:
            content = f"# {title}\n\nCreated: {datetime.now().isoformat()}\n\n"

        # Write file
        file_path.write_text(content, encoding="utf-8")

        # Build Note object without touching the database
        relative_path = str(file_path.relative_to(self.notes_dir))
        note = Note(
            file_path=relative_path,
            title=title,
            entity_type=entity_type,
            entity_id=entity_id,
            created_at=datetime.fromtimestamp(file_path.stat().st_mtime),
            updated_at=datetime.fromtimestamp(file_path.stat().st_mtime),
            id=None,
        )

        return note

    def get_note_path(self, note: Note) -> Path:
        """Get absolute path to note file.

        Args:
            note: Note object

        Returns:
            Absolute path to note file
        """
        return self.notes_dir / note.file_path

    def read_note(self, note: Note) -> str:
        """Read note content.

        Args:
            note: Note object

        Returns:
            Note content
        """
        file_path = self.get_note_path(note)
        if file_path.exists():
            return file_path.read_text(encoding="utf-8")
        return ""

    def update_note(self, note: Note, content: str) -> None:
        """Update note content.

        Args:
            note: Note object
            content: New content
        """
        file_path = self.get_note_path(note)
        file_path.write_text(content, encoding="utf-8")

    def delete_note(self, note: Note) -> None:
        """Delete a note file and database entry.

        Args:
            note: Note object to delete
        """
        # Delete file
        file_path = self.get_note_path(note)
        if file_path.exists():
            file_path.unlink()

        # Delete from database
        note.delete()

    def list_notes(
        self,
        entity_type: str | None = None,
        entity_id: str | None = None,
    ) -> list[Note]:
        """List notes from the filesystem as the source of truth."""
        notes: list[Note] = []

        if entity_type and entity_id:
            base = self._entity_dir(entity_type, entity_id)
            if base.exists():
                for file_path in sorted(base.glob("**/*.md")):
                    note = self._note_from_file(file_path, entity_type, entity_id)
                    if note:
                        notes.append(note)
            return sorted(notes, key=lambda n: n.created_at or datetime.min, reverse=True)

        # Standalone notes
        standalone_dir = self.notes_dir / "standalone"
        if standalone_dir.exists():
            for file_path in sorted(standalone_dir.glob("*.md")):
                note = self._note_from_file(file_path, "standalone", None)
                if note:
                    notes.append(note)

        return sorted(notes, key=lambda n: n.created_at or datetime.min, reverse=True)

    def open_in_editor(self, note: Note) -> bool:
        """Open note in system editor.

        Args:
            note: Note to edit

        Returns:
            True if editor opened successfully
        """
        config = get_config()
        editor = config.editor
        file_path = self.get_note_path(note)

        try:
            subprocess.run([editor, str(file_path)], check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            # Fallback editors
            for fallback in ["vim", "nano", "vi"]:
                try:
                    subprocess.run([fallback, str(file_path)], check=True)
                    return True
                except (subprocess.CalledProcessError, FileNotFoundError):
                    continue

        return False

    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename to remove invalid characters.

        Args:
            filename: Original filename

        Returns:
            Sanitized filename
        """
        # Replace invalid characters with hyphens
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, "-")

        # Replace spaces with hyphens
        filename = filename.replace(" ", "-")

        # Remove consecutive hyphens
        while "--" in filename:
            filename = filename.replace("--", "-")

        # Trim hyphens from ends
        filename = filename.strip("-")

        # Limit length
        if len(filename) > 100:
            filename = filename[:100]

        return filename.lower()

    def _entity_dir(self, entity_type: str, entity_id: str) -> Path:
        """Return entity directory path."""
        if entity_type == "epic":
            return self.notes_dir / "epics" / entity_id / "notes"
        if entity_type == "task":
            return self.notes_dir / "tasks" / entity_id
        if entity_type == "calendar":
            return self.notes_dir / "calendar" / entity_id
        return self.notes_dir / "standalone"

    def _note_from_file(
        self, file_path: Path, entity_type: str | None, entity_id: str | None
    ) -> Note | None:
        """Build a Note object from a file."""
        if not file_path.exists():
            return None

        title = file_path.stem.replace("-", " ")
        try:
            for line in file_path.read_text(encoding="utf-8").splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
        except OSError:
            return None

        stat = file_path.stat()
        return Note(
            id=None,
            file_path=str(file_path.relative_to(self.notes_dir)),
            title=title,
            entity_type=entity_type,
            entity_id=entity_id,
            created_at=datetime.fromtimestamp(stat.st_mtime),
            updated_at=datetime.fromtimestamp(stat.st_mtime),
        )

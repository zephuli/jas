"""Tests for notes manager (filesystem source of truth)."""

from jas.notes.manager import NotesManager


def test_initialize_directories(notes_manager):
    """Test directory initialization."""
    notes_dir = notes_manager.notes_dir

    assert notes_dir.exists()
    assert (notes_dir / "epics").exists()
    assert (notes_dir / "tasks").exists()
    assert (notes_dir / "calendar").exists()
    assert (notes_dir / "standalone").exists()


def test_create_standalone_note(notes_manager):
    """Test creating a standalone note."""
    note = notes_manager.create_note(
        title="Test Note",
        content="# Test Note\n\nThis is a test.",
    )

    assert note.id is None
    assert note.title == "Test Note"
    assert note.entity_type is None

    # Verify file was created
    file_path = notes_manager.get_note_path(note)
    assert file_path.exists()

    # Read content
    content = notes_manager.read_note(note)
    assert "Test Note" in content
    assert "This is a test." in content


def test_create_epic_note(notes_manager):
    """Test creating a note associated with an epic."""
    # Create note for epic
    note = notes_manager.create_note(
        title="Epic Progress",
        entity_type="epic",
        entity_id="123",
        content="# Epic Progress\n\nMade good progress today.",
    )

    assert note.entity_type == "epic"
    assert note.entity_id == "123"

    # Verify file location
    file_path = notes_manager.get_note_path(note)
    assert "epics/123/notes" in str(file_path)
    assert file_path.exists()


def test_update_note(notes_manager):
    """Test updating note content."""
    note = notes_manager.create_note(
        title="Test Note",
        content="Original content",
    )

    # Update content
    new_content = "Updated content"
    notes_manager.update_note(note, new_content)

    # Read and verify
    content = notes_manager.read_note(note)
    assert content == new_content


def test_delete_note(notes_manager):
    """Test deleting a note."""
    note = notes_manager.create_note(
        title="To Delete",
        content="This will be deleted",
    )

    file_path = notes_manager.get_note_path(note)
    assert file_path.exists()

    # Delete
    notes_manager.delete_note(note)

    # Verify file is gone
    assert not file_path.exists()


def test_list_notes(notes_manager):
    """Test listing notes from filesystem."""
    notes_manager.create_note(title="Standalone 1")
    notes_manager.create_note(title="Standalone 2")
    notes_manager.create_note(
        title="Epic Note",
        entity_type="epic",
        entity_id="42",
    )
    notes_manager.create_note(
        title="Task Note",
        entity_type="task",
        entity_id="7",
    )

    # List standalone notes
    standalone = notes_manager.list_notes()
    titles = {n.title for n in standalone}
    assert {"Standalone 1", "Standalone 2"}.issubset(titles)

    # List epic notes
    epic_notes = notes_manager.list_notes(entity_type="epic", entity_id="42")
    assert len(epic_notes) == 1
    assert epic_notes[0].title == "Epic Note"

    # List task notes
    task_notes = notes_manager.list_notes(entity_type="task", entity_id="7")
    assert len(task_notes) == 1
    assert task_notes[0].title == "Task Note"


def test_sanitize_filename(notes_manager):
    """Test filename sanitization."""
    result = notes_manager._sanitize_filename("Test: File/Name with Spaces")
    assert result == "test-file-name-with-spaces"

    result = notes_manager._sanitize_filename("Multiple---Hyphens")
    assert result == "multiple-hyphens"

    result = notes_manager._sanitize_filename("  Leading and Trailing  ")
    assert result == "leading-and-trailing"

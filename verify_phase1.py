#!/usr/bin/env python3
"""Verification script for Phase 1 implementation."""

import sys
import tempfile
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from jas.config import Config
from jas.database.connection import DatabaseConnection
from jas.database.models import Epic, Task
from jas.database.schema import initialize_database
from jas.notes.manager import NotesManager


def test_config():
    """Test configuration."""
    print("Testing configuration...")
    config = Config()
    assert config.database_path is not None
    assert config.notes_directory is not None
    print("✓ Configuration works")


def test_database():
    """Test database functionality."""
    print("\nTesting database...")

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"

        # Initialize
        initialize_database(db_path)
        print("✓ Database initialized")

        # Test direct database operations
        db = DatabaseConnection(db_path)

        # Test direct insert
        cursor = db.execute(
            "INSERT INTO epics (title, description, status) VALUES (?, ?, ?)",
            ("Test Epic", "Testing", "active"),
        )
        epic_id = cursor.lastrowid
        cursor.close()
        print(f"✓ Epic created with ID {epic_id}")

        # Retrieve epic
        row = db.fetch_one("SELECT * FROM epics WHERE id = ?", (epic_id,))
        assert row is not None
        assert row["title"] == "Test Epic"
        print("✓ Epic retrieved successfully")

        # Test task
        cursor = db.execute(
            "INSERT INTO tasks (title, priority, status) VALUES (?, ?, ?)",
            ("Test Task", 0, "todo"),
        )
        task_id = cursor.lastrowid
        cursor.close()
        print(f"✓ Task created with ID {task_id}")

        # Retrieve task
        row = db.fetch_one("SELECT * FROM tasks WHERE id = ?", (task_id,))
        assert row is not None
        assert row["title"] == "Test Task"
        print("✓ Task retrieved successfully")

        db.close()


def test_notes():
    """Test notes management."""
    print("\nTesting notes management...")

    with tempfile.TemporaryDirectory() as tmpdir:
        notes_dir = Path(tmpdir) / "notes"

        # Initialize manager
        manager = NotesManager(notes_dir)
        manager.initialize_directories()
        print("✓ Notes directories created")

        # Verify structure
        assert (notes_dir / "epics").exists()
        assert (notes_dir / "tasks").exists()
        assert (notes_dir / "calendar").exists()
        assert (notes_dir / "standalone").exists()
        print("✓ Directory structure verified")


def main():
    """Run all verification tests."""
    print("=" * 60)
    print("JAS Phase 1 Verification")
    print("=" * 60)

    try:
        test_config()
        test_database()
        test_notes()

        print("\n" + "=" * 60)
        print("✓ ALL PHASE 1 TESTS PASSED")
        print("=" * 60)
        print("\nPhase 1 Foundation is complete!")
        print("\nNext steps:")
        print("1. Install dependencies: nix-shell -p python3Packages.textual python3Packages.icalendar python3Packages.pytest")
        print("2. Initialize JAS: python3 -m jas init")
        print("3. Run JAS: python3 -m jas run")
        print("4. Run tests: pytest (when pytest is installed)")

        return 0

    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

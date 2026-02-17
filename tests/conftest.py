"""Pytest configuration and fixtures."""

import tempfile
from pathlib import Path

import pytest

from jas.config import Config
from jas.database.connection import DatabaseConnection
from jas.database.schema import initialize_database
from jas.notes.manager import NotesManager


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def test_config(temp_dir):
    """Create test configuration."""
    config_data = {
        "database": {
            "path": str(temp_dir / "test.db"),
        },
        "notes": {
            "directory": str(temp_dir / "notes"),
            "editor": "vim",
        },
        "calendar": {
            "ical_sources": [],
            "sync_interval_minutes": 15,
        },
        "time_manager": {
            "session_duration_minutes": 30,
            "break_duration_minutes": 5,
            "meeting_warning_minutes": 10,
        },
        "notifications": {
            "enabled": False,
            "sound": False,
        },
    }

    # Create a temporary config
    config = Config.__new__(Config)
    config.config_path = temp_dir / "config.toml"
    config._config = config_data

    return config


@pytest.fixture
def test_db(test_config):
    """Create test database with schema and patch globals."""
    db_path = Path(test_config.get("database.path"))
    initialize_database(db_path)

    db = DatabaseConnection(db_path)
    yield db

    # Cleanup
    db.close()
    if db_path.exists():
        db_path.unlink()


@pytest.fixture(autouse=True)
def override_singletons(test_config, test_db):
    """Force code to use test config/db singletons."""
    import jas.config as config_module
    import jas.database.connection as conn_module

    config_module._config = test_config
    conn_module._db = test_db
    yield
    conn_module._db = None


@pytest.fixture
def notes_manager(test_config):
    """Create notes manager with test directory."""
    notes_dir = Path(test_config.get("notes.directory"))
    manager = NotesManager(notes_dir)
    manager.initialize_directories()

    yield manager

    # Cleanup is handled by temp_dir fixture

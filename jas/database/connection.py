"""Database connection management."""

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from jas.config import get_config


class DatabaseConnection:
    """Thread-safe database connection manager."""

    def __init__(self, db_path: Path | None = None):
        """Initialize connection manager.

        Args:
            db_path: Path to database file. Uses config default if not provided.
        """
        if db_path is None:
            config = get_config()
            db_path = config.database_path

        self.db_path = db_path
        self._local = threading.local()

    def _get_connection(self) -> sqlite3.Connection:
        """Get or create thread-local connection."""
        if not hasattr(self._local, "connection") or self._local.connection is None:
            conn = sqlite3.connect(
                self.db_path,
                timeout=30.0,  # Wait up to 30 seconds for lock
                check_same_thread=False,
            )
            # Enable foreign keys
            conn.execute("PRAGMA foreign_keys=ON")
            # Use Row factory for dict-like access
            conn.row_factory = sqlite3.Row
            self._local.connection = conn

        return self._local.connection

    @contextmanager
    def get_cursor(self) -> Generator[sqlite3.Cursor, None, None]:
        """Get a database cursor with automatic commit/rollback.

        Yields:
            Database cursor
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def close(self) -> None:
        """Close thread-local connection."""
        if hasattr(self._local, "connection") and self._local.connection is not None:
            self._local.connection.close()
            self._local.connection = None

    def execute(self, query: str, params: tuple | None = None) -> sqlite3.Cursor:
        """Execute a query and return cursor.

        Args:
            query: SQL query
            params: Query parameters

        Returns:
            Cursor with results
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        conn.commit()
        return cursor

    def execute_many(self, query: str, params_list: list[tuple]) -> None:
        """Execute a query with multiple parameter sets.

        Args:
            query: SQL query
            params_list: List of parameter tuples
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.executemany(query, params_list)
        conn.commit()
        cursor.close()

    def fetch_one(self, query: str, params: tuple | None = None) -> sqlite3.Row | None:
        """Fetch one row.

        Args:
            query: SQL query
            params: Query parameters

        Returns:
            Row or None if no results
        """
        cursor = self.execute(query, params)
        result = cursor.fetchone()
        cursor.close()
        return result

    def fetch_all(self, query: str, params: tuple | None = None) -> list[sqlite3.Row]:
        """Fetch all rows.

        Args:
            query: SQL query
            params: Query parameters

        Returns:
            List of rows
        """
        cursor = self.execute(query, params)
        results = cursor.fetchall()
        cursor.close()
        return results


# Global database connection
_db: DatabaseConnection | None = None


def get_db() -> DatabaseConnection:
    """Get global database connection instance."""
    global _db
    if _db is None:
        _db = DatabaseConnection()
    return _db

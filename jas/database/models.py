"""Data models for JAS entities."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from jas.database.connection import get_db


@dataclass
class Epic:
    """Epic model representing a long-running project."""

    id: int | None = None
    title: str = ""
    description: str | None = None
    status: str = "active"
    current_goal: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_row(cls, row: Any) -> "Epic":
        """Create Epic from database row."""
        return cls(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=row["status"],
            current_goal=row["current_goal"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None,
        )

    def save(self) -> int:
        """Save epic to database. Returns epic ID."""
        db = get_db()

        if self.id is None:
            # Insert new epic
            cursor = db.execute(
                """
                INSERT INTO epics (title, description, status, current_goal)
                VALUES (?, ?, ?, ?)
                """,
                (self.title, self.description, self.status, self.current_goal),
            )
            self.id = cursor.lastrowid
            cursor.close()
        else:
            # Update existing epic
            db.execute(
                """
                UPDATE epics
                SET title = ?, description = ?, status = ?, current_goal = ?
                WHERE id = ?
                """,
                (self.title, self.description, self.status, self.current_goal, self.id),
            )

        return self.id

    @classmethod
    def get_by_id(cls, epic_id: int) -> "Epic | None":
        """Get epic by ID."""
        db = get_db()
        row = db.fetch_one("SELECT * FROM epics WHERE id = ?", (epic_id,))
        return cls.from_row(row) if row else None

    @classmethod
    def get_all(cls, status: str | None = None) -> list["Epic"]:
        """Get all epics, optionally filtered by status."""
        db = get_db()

        if status:
            rows = db.fetch_all("SELECT * FROM epics WHERE status = ? ORDER BY updated_at DESC", (status,))
        else:
            rows = db.fetch_all("SELECT * FROM epics ORDER BY updated_at DESC")

        return [cls.from_row(row) for row in rows]

    def delete(self) -> None:
        """Delete this epic from database."""
        if self.id is not None:
            db = get_db()
            db.execute("DELETE FROM epics WHERE id = ?", (self.id,))


@dataclass
class Task:
    """Task model."""

    id: int | None = None
    title: str = ""
    description: str | None = None
    priority: int = 1
    status: str = "todo"
    epic_id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    completed_at: datetime | None = None

    @classmethod
    def from_row(cls, row: Any) -> "Task":
        """Create Task from database row."""
        return cls(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            priority=row["priority"],
            status=row["status"],
            epic_id=row["epic_id"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None,
            completed_at=datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None,
        )

    def save(self) -> int:
        """Save task to database. Returns task ID."""
        db = get_db()

        if self.id is None:
            # Insert new task
            cursor = db.execute(
                """
                INSERT INTO tasks (title, description, priority, status, epic_id, completed_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    self.title,
                    self.description,
                    self.priority,
                    self.status,
                    self.epic_id,
                    self.completed_at.isoformat() if self.completed_at else None,
                ),
            )
            self.id = cursor.lastrowid
            cursor.close()
        else:
            # Update existing task
            db.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, priority = ?, status = ?, epic_id = ?, completed_at = ?
                WHERE id = ?
                """,
                (
                    self.title,
                    self.description,
                    self.priority,
                    self.status,
                    self.epic_id,
                    self.completed_at.isoformat() if self.completed_at else None,
                    self.id,
                ),
            )

        return self.id

    @classmethod
    def get_by_id(cls, task_id: int) -> "Task | None":
        """Get task by ID."""
        db = get_db()
        row = db.fetch_one("SELECT * FROM tasks WHERE id = ?", (task_id,))
        return cls.from_row(row) if row else None

    @classmethod
    def get_all(cls, status: str | None = None, priority: int | None = None) -> list["Task"]:
        """Get all tasks, optionally filtered by status and/or priority."""
        db = get_db()

        if status and priority is not None:
            rows = db.fetch_all(
                "SELECT * FROM tasks WHERE status = ? AND priority = ? ORDER BY priority, created_at",
                (status, priority),
            )
        elif status:
            rows = db.fetch_all(
                "SELECT * FROM tasks WHERE status = ? ORDER BY priority, created_at",
                (status,),
            )
        elif priority is not None:
            rows = db.fetch_all(
                "SELECT * FROM tasks WHERE priority = ? ORDER BY created_at",
                (priority,),
            )
        else:
            rows = db.fetch_all("SELECT * FROM tasks ORDER BY priority, created_at")

        return [cls.from_row(row) for row in rows]

    @classmethod
    def get_by_epic(cls, epic_id: int) -> list["Task"]:
        """Get all tasks for an epic."""
        db = get_db()
        rows = db.fetch_all(
            "SELECT * FROM tasks WHERE epic_id = ? ORDER BY priority, created_at",
            (epic_id,),
        )
        return [cls.from_row(row) for row in rows]

    def delete(self) -> None:
        """Delete this task from database."""
        if self.id is not None:
            db = get_db()
            db.execute("DELETE FROM tasks WHERE id = ?", (self.id,))


@dataclass
class Note:
    """Note model."""

    id: int | None = None
    file_path: str = ""
    title: str = ""
    entity_type: str | None = None
    entity_id: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_row(cls, row: Any) -> "Note":
        """Create Note from database row."""
        return cls(
            id=row["id"],
            file_path=row["file_path"],
            title=row["title"],
            entity_type=row["entity_type"],
            entity_id=row["entity_id"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None,
        )

    def save(self) -> int:
        """Save note to database. Returns note ID."""
        db = get_db()

        if self.id is None:
            # Insert new note
            cursor = db.execute(
                """
                INSERT INTO notes (file_path, title, entity_type, entity_id)
                VALUES (?, ?, ?, ?)
                """,
                (self.file_path, self.title, self.entity_type, self.entity_id),
            )
            self.id = cursor.lastrowid
            cursor.close()
        else:
            # Update existing note
            db.execute(
                """
                UPDATE notes
                SET file_path = ?, title = ?, entity_type = ?, entity_id = ?
                WHERE id = ?
                """,
                (self.file_path, self.title, self.entity_type, self.entity_id, self.id),
            )

        return self.id

    @classmethod
    def get_by_id(cls, note_id: int) -> "Note | None":
        """Get note by ID."""
        db = get_db()
        row = db.fetch_one("SELECT * FROM notes WHERE id = ?", (note_id,))
        return cls.from_row(row) if row else None

    @classmethod
    def get_by_entity(cls, entity_type: str, entity_id: str) -> list["Note"]:
        """Get all notes for an entity."""
        db = get_db()
        rows = db.fetch_all(
            "SELECT * FROM notes WHERE entity_type = ? AND entity_id = ? ORDER BY created_at DESC",
            (entity_type, entity_id),
        )
        return [cls.from_row(row) for row in rows]

    def delete(self) -> None:
        """Delete this note from database."""
        if self.id is not None:
            db = get_db()
            db.execute("DELETE FROM notes WHERE id = ?", (self.id,))


@dataclass
class CalendarEvent:
    """Calendar event model."""

    id: int | None = None
    event_uid: str = ""
    title: str = ""
    start_time: datetime | None = None
    end_time: datetime | None = None
    location: str | None = None
    description: str | None = None
    last_synced: datetime | None = None

    @classmethod
    def from_row(cls, row: Any) -> "CalendarEvent":
        """Create CalendarEvent from database row."""
        return cls(
            id=row["id"],
            event_uid=row["event_uid"],
            title=row["title"],
            start_time=datetime.fromisoformat(row["start_time"]) if row["start_time"] else None,
            end_time=datetime.fromisoformat(row["end_time"]) if row["end_time"] else None,
            location=row["location"],
            description=row["description"],
            last_synced=datetime.fromisoformat(row["last_synced"]) if row["last_synced"] else None,
        )

    def save(self) -> int:
        """Save calendar event to database. Returns event ID."""
        db = get_db()

        if self.id is None:
            # Insert new event (or replace if UID exists)
            cursor = db.execute(
                """
                INSERT OR REPLACE INTO calendar_events
                (event_uid, title, start_time, end_time, location, description)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    self.event_uid,
                    self.title,
                    self.start_time.isoformat() if self.start_time else None,
                    self.end_time.isoformat() if self.end_time else None,
                    self.location,
                    self.description,
                ),
            )
            self.id = cursor.lastrowid
            cursor.close()
        else:
            # Update existing event
            db.execute(
                """
                UPDATE calendar_events
                SET event_uid = ?, title = ?, start_time = ?, end_time = ?, location = ?, description = ?
                WHERE id = ?
                """,
                (
                    self.event_uid,
                    self.title,
                    self.start_time.isoformat() if self.start_time else None,
                    self.end_time.isoformat() if self.end_time else None,
                    self.location,
                    self.description,
                    self.id,
                ),
            )

        return self.id

    @classmethod
    def get_by_uid(cls, event_uid: str) -> "CalendarEvent | None":
        """Get event by UID."""
        db = get_db()
        row = db.fetch_one("SELECT * FROM calendar_events WHERE event_uid = ?", (event_uid,))
        return cls.from_row(row) if row else None

    @classmethod
    def get_upcoming(cls, start: datetime, end: datetime) -> list["CalendarEvent"]:
        """Get events in a time range."""
        db = get_db()
        rows = db.fetch_all(
            """
            SELECT * FROM calendar_events
            WHERE start_time >= ? AND start_time < ?
            ORDER BY start_time
            """,
            (start.isoformat(), end.isoformat()),
        )
        return [cls.from_row(row) for row in rows]


@dataclass
class TimeSession:
    """Time manager session model."""

    id: int | None = None
    session_type: str = "task"
    entity_id: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    duration_minutes: int = 30
    completed: bool = False
    notes: str | None = None

    @classmethod
    def from_row(cls, row: Any) -> "TimeSession":
        """Create TimeSession from database row."""
        return cls(
            id=row["id"],
            session_type=row["session_type"],
            entity_id=row["entity_id"],
            start_time=datetime.fromisoformat(row["start_time"]) if row["start_time"] else None,
            end_time=datetime.fromisoformat(row["end_time"]) if row["end_time"] else None,
            duration_minutes=row["duration_minutes"],
            completed=bool(row["completed"]),
            notes=row["notes"],
        )

    def save(self) -> int:
        """Save session to database. Returns session ID."""
        db = get_db()

        if self.id is None:
            # Insert new session
            cursor = db.execute(
                """
                INSERT INTO time_sessions
                (session_type, entity_id, start_time, end_time, duration_minutes, completed, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self.session_type,
                    self.entity_id,
                    self.start_time.isoformat() if self.start_time else None,
                    self.end_time.isoformat() if self.end_time else None,
                    self.duration_minutes,
                    self.completed,
                    self.notes,
                ),
            )
            self.id = cursor.lastrowid
            cursor.close()
        else:
            # Update existing session
            db.execute(
                """
                UPDATE time_sessions
                SET session_type = ?, entity_id = ?, start_time = ?, end_time = ?,
                    duration_minutes = ?, completed = ?, notes = ?
                WHERE id = ?
                """,
                (
                    self.session_type,
                    self.entity_id,
                    self.start_time.isoformat() if self.start_time else None,
                    self.end_time.isoformat() if self.end_time else None,
                    self.duration_minutes,
                    self.completed,
                    self.notes,
                    self.id,
                ),
            )

        return self.id

    @classmethod
    def get_by_id(cls, session_id: int) -> "TimeSession | None":
        """Get session by ID."""
        db = get_db()
        row = db.fetch_one("SELECT * FROM time_sessions WHERE id = ?", (session_id,))
        return cls.from_row(row) if row else None

    @classmethod
    def get_recent(cls, limit: int = 10) -> list["TimeSession"]:
        """Get recent sessions."""
        db = get_db()
        rows = db.fetch_all(
            "SELECT * FROM time_sessions ORDER BY start_time DESC LIMIT ?",
            (limit,),
        )
        return [cls.from_row(row) for row in rows]

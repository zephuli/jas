"""Data export functionality."""

import json
from datetime import datetime
from pathlib import Path

from jas.database.models import Epic, Task, TimeSession


def export_to_json(output_path: Path) -> None:
    """Export all data to JSON.

    Args:
        output_path: Output file path
    """
    data = {
        "export_date": datetime.now().isoformat(),
        "epics": [],
        "tasks": [],
        "sessions": [],
    }

    # Export epics
    epics = Epic.get_all()
    for epic in epics:
        data["epics"].append(
            {
                "id": epic.id,
                "title": epic.title,
                "description": epic.description,
                "status": epic.status,
                "current_goal": epic.current_goal,
                "created_at": epic.created_at.isoformat() if epic.created_at else None,
            }
        )

    # Export tasks
    tasks = Task.get_all()
    for task in tasks:
        data["tasks"].append(
            {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "priority": task.priority,
                "status": task.status,
                "epic_id": task.epic_id,
                "created_at": task.created_at.isoformat() if task.created_at else None,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            }
        )

    # Export sessions
    sessions = TimeSession.get_recent(limit=1000)
    for session in sessions:
        data["sessions"].append(
            {
                "id": session.id,
                "session_type": session.session_type,
                "entity_id": session.entity_id,
                "start_time": session.start_time.isoformat() if session.start_time else None,
                "end_time": session.end_time.isoformat() if session.end_time else None,
                "duration_minutes": session.duration_minutes,
                "completed": session.completed,
                "notes": session.notes,
            }
        )

    # Write to file
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def export_to_csv(output_dir: Path) -> None:
    """Export data to CSV files.

    Args:
        output_dir: Output directory
    """
    import csv

    output_dir.mkdir(parents=True, exist_ok=True)

    # Export epics
    epics = Epic.get_all()
    with open(output_dir / "epics.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Title", "Description", "Status", "Current Goal", "Created At"])

        for epic in epics:
            writer.writerow(
                [
                    epic.id,
                    epic.title,
                    epic.description or "",
                    epic.status,
                    epic.current_goal or "",
                    epic.created_at.isoformat() if epic.created_at else "",
                ]
            )

    # Export tasks
    tasks = Task.get_all()
    with open(output_dir / "tasks.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["ID", "Title", "Description", "Priority", "Status", "Epic ID", "Created At", "Completed At"]
        )

        for task in tasks:
            writer.writerow(
                [
                    task.id,
                    task.title,
                    task.description or "",
                    task.priority,
                    task.status,
                    task.epic_id or "",
                    task.created_at.isoformat() if task.created_at else "",
                    task.completed_at.isoformat() if task.completed_at else "",
                ]
            )

    # Export sessions
    sessions = TimeSession.get_recent(limit=1000)
    with open(output_dir / "sessions.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "ID",
                "Type",
                "Entity ID",
                "Start Time",
                "End Time",
                "Duration (min)",
                "Completed",
                "Notes",
            ]
        )

        for session in sessions:
            writer.writerow(
                [
                    session.id,
                    session.session_type,
                    session.entity_id or "",
                    session.start_time.isoformat() if session.start_time else "",
                    session.end_time.isoformat() if session.end_time else "",
                    session.duration_minutes,
                    session.completed,
                    session.notes or "",
                ]
            )

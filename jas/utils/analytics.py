"""Analytics and reporting."""

from datetime import datetime, timedelta

from jas.database.connection import get_db
from jas.database.models import Epic, Task, TimeSession


class Analytics:
    """Analytics and reporting."""

    def get_task_completion_rate(self, days: int = 30) -> dict:
        """Get task completion statistics.

        Args:
            days: Number of days to analyze

        Returns:
            Dict with completion statistics
        """
        cutoff = datetime.now() - timedelta(days=days)

        db = get_db()

        # Total tasks created in period
        total_row = db.fetch_one(
            "SELECT COUNT(*) as count FROM tasks WHERE created_at >= ?",
            (cutoff.isoformat(),),
        )
        total = total_row["count"] if total_row else 0

        # Completed tasks in period
        completed_row = db.fetch_one(
            "SELECT COUNT(*) as count FROM tasks WHERE completed_at >= ?",
            (cutoff.isoformat(),),
        )
        completed = completed_row["count"] if completed_row else 0

        # By priority
        priority_stats = {}
        for priority in [0, 1, 2, 3]:
            p_total = db.fetch_one(
                "SELECT COUNT(*) as count FROM tasks WHERE priority = ? AND created_at >= ?",
                (priority, cutoff.isoformat()),
            )
            p_completed = db.fetch_one(
                "SELECT COUNT(*) as count FROM tasks WHERE priority = ? AND completed_at >= ?",
                (priority, cutoff.isoformat()),
            )

            priority_stats[f"P{priority}"] = {
                "total": p_total["count"] if p_total else 0,
                "completed": p_completed["count"] if p_completed else 0,
            }

        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "completion_rate": (completed / total * 100) if total > 0 else 0,
            "by_priority": priority_stats,
        }

    def get_time_spent_by_epic(self) -> dict:
        """Get time spent on each epic.

        Returns:
            Dict mapping epic_id to minutes spent
        """
        db = get_db()
        rows = db.fetch_all(
            """
            SELECT entity_id, SUM(duration_minutes) as total_minutes
            FROM time_sessions
            WHERE session_type = 'epic' AND completed = 1
            GROUP BY entity_id
            """
        )

        result = {}
        for row in rows:
            if row["entity_id"]:
                epic = Epic.get_by_id(int(row["entity_id"]))
                if epic:
                    result[epic.title] = row["total_minutes"]

        return result

    def get_time_spent_by_type(self, days: int = 30) -> dict:
        """Get time spent by session type.

        Args:
            days: Number of days to analyze

        Returns:
            Dict with time spent by type
        """
        cutoff = datetime.now() - timedelta(days=days)

        db = get_db()
        rows = db.fetch_all(
            """
            SELECT session_type, SUM(duration_minutes) as total_minutes, COUNT(*) as count
            FROM time_sessions
            WHERE completed = 1 AND start_time >= ?
            GROUP BY session_type
            """,
            (cutoff.isoformat(),),
        )

        result = {}
        for row in rows:
            result[row["session_type"]] = {
                "total_minutes": row["total_minutes"],
                "sessions": row["count"],
            }

        return result

    def get_productivity_summary(self, days: int = 7) -> dict:
        """Get overall productivity summary.

        Args:
            days: Number of days to analyze

        Returns:
            Dict with productivity metrics
        """
        task_stats = self.get_task_completion_rate(days)
        time_stats = self.get_time_spent_by_type(days)

        # Calculate total time
        total_minutes = sum(stat["total_minutes"] for stat in time_stats.values())

        return {
            "period_days": days,
            "tasks_completed": task_stats["completed_tasks"],
            "completion_rate": task_stats["completion_rate"],
            "total_time_minutes": total_minutes,
            "total_sessions": sum(stat["sessions"] for stat in time_stats.values()),
            "time_by_type": time_stats,
        }

    def get_active_epics_summary(self) -> list[dict]:
        """Get summary of all active epics.

        Returns:
            List of epic summaries
        """
        epics = Epic.get_all(status="active")
        summaries = []

        for epic in epics:
            # Get tasks for epic
            tasks = Task.get_by_epic(epic.id)

            # Get time spent
            db = get_db()
            time_row = db.fetch_one(
                """
                SELECT SUM(duration_minutes) as total_minutes
                FROM time_sessions
                WHERE session_type = 'epic' AND entity_id = ? AND completed = 1
                """,
                (str(epic.id),),
            )

            summaries.append(
                {
                    "title": epic.title,
                    "current_goal": epic.current_goal,
                    "total_tasks": len(tasks),
                    "completed_tasks": len([t for t in tasks if t.status == "done"]),
                    "time_spent_minutes": time_row["total_minutes"] if time_row and time_row["total_minutes"] else 0,
                }
            )

        return summaries

"""Time manager scheduling logic."""

from dataclasses import dataclass
from datetime import datetime, timedelta

from jas.calendar.event_manager import EventManager
from jas.database.models import Epic, Task, TimeSession


@dataclass
class Recommendation:
    """Work session recommendation."""

    session_type: str  # 'meeting', 'task', 'epic', 'break'
    entity_id: str | None
    title: str
    description: str
    priority_reason: str
    duration_minutes: int = 30


class Scheduler:
    """Intelligent task scheduler."""

    def __init__(self):
        """Initialize scheduler."""
        self.event_manager = EventManager()

    def get_all_recommendations(self, now: datetime | None = None) -> list[Recommendation]:
        """Get all work recommendations in priority order.

        Priority order:
        1. Meetings from calendar
        2. P0 tasks (all)
        3. Active epics
        4. P1 tasks (all)
        5. P2 tasks (all)
        6. P3 tasks (all)
        7. Break if nothing else

        Args:
            now: Current time (defaults to datetime.now())

        Returns:
            List of recommendations in priority order
        """
        if now is None:
            now = datetime.now()

        recommendations = []

        # 1. Check for current or upcoming meeting
        current_event = self.event_manager.get_current_event()
        if current_event:
            recommendations.append(Recommendation(
                session_type="meeting",
                entity_id=current_event.event_uid,
                title=current_event.title,
                description=f"Meeting in progress until {current_event.end_time.strftime('%H:%M')}",
                priority_reason="Active calendar event",
                duration_minutes=int((current_event.end_time - now).total_seconds() / 60),
            ))

        # Check for meeting starting soon (within next 30 minutes)
        next_event = self.event_manager.get_next_event()
        if next_event:
            time_until = (next_event.start_time - now).total_seconds() / 60
            if 0 < time_until < 30:
                recommendations.append(Recommendation(
                    session_type="break",
                    entity_id=None,
                    title="Prepare for upcoming meeting",
                    description=f"Meeting '{next_event.title}' starts at {next_event.start_time.strftime('%H:%M')}",
                    priority_reason="Meeting starting soon",
                    duration_minutes=int(time_until),
                ))

        # 2. Add all P0 tasks
        p0_tasks = Task.get_all(priority=0, status="todo") + Task.get_all(priority=0, status="in_progress")
        for task in p0_tasks:
            recommendations.append(Recommendation(
                session_type="task",
                entity_id=str(task.id),
                title=task.title,
                description=task.description or "No description",
                priority_reason="P0 - Critical Priority",
                duration_minutes=30,
            ))

        # 3. Add all active epics
        active_epics = Epic.get_all(status="active")
        for epic in active_epics:
            recommendations.append(Recommendation(
                session_type="epic",
                entity_id=str(epic.id),
                title=f"Work on: {epic.title}",
                description=epic.current_goal or epic.description or "Continue epic work",
                priority_reason="Active Epic",
                duration_minutes=30,
            ))

        # 4. Add all P1 tasks
        p1_tasks = Task.get_all(priority=1, status="todo") + Task.get_all(priority=1, status="in_progress")
        for task in p1_tasks:
            recommendations.append(Recommendation(
                session_type="task",
                entity_id=str(task.id),
                title=task.title,
                description=task.description or "No description",
                priority_reason="P1 - High Priority",
                duration_minutes=30,
            ))

        # 5. Add all P2 tasks
        p2_tasks = Task.get_all(priority=2, status="todo") + Task.get_all(priority=2, status="in_progress")
        for task in p2_tasks:
            recommendations.append(Recommendation(
                session_type="task",
                entity_id=str(task.id),
                title=task.title,
                description=task.description or "No description",
                priority_reason="P2 - Medium Priority",
                duration_minutes=30,
            ))

        # 6. Add all P3 tasks
        p3_tasks = Task.get_all(priority=3, status="todo") + Task.get_all(priority=3, status="in_progress")
        for task in p3_tasks:
            recommendations.append(Recommendation(
                session_type="task",
                entity_id=str(task.id),
                title=task.title,
                description=task.description or "No description",
                priority_reason="P3 - Low Priority",
                duration_minutes=30,
            ))

        # 7. Default to break if nothing else
        if not recommendations:
            recommendations.append(Recommendation(
                session_type="break",
                entity_id=None,
                title="Take a break",
                description="No urgent tasks. Consider planning or taking a break.",
                priority_reason="No urgent work",
                duration_minutes=30,
            ))

        return recommendations

    def get_recommendation(self, now: datetime | None = None) -> Recommendation:
        """Get top work recommendation for the current time.

        Args:
            now: Current time (defaults to datetime.now())

        Returns:
            Top priority recommendation
        """
        recommendations = self.get_all_recommendations(now)
        return recommendations[0] if recommendations else Recommendation(
            session_type="break",
            entity_id=None,
            title="Take a break",
            description="No urgent tasks. Consider planning or taking a break.",
            priority_reason="No urgent work",
            duration_minutes=30,
        )

    def start_session(self, recommendation: Recommendation) -> TimeSession:
        """Start a new work session based on recommendation.

        Args:
            recommendation: Work recommendation

        Returns:
            Created TimeSession
        """
        session = TimeSession(
            session_type=recommendation.session_type,
            entity_id=recommendation.entity_id,
            start_time=datetime.now(),
            duration_minutes=recommendation.duration_minutes,
            completed=False,
        )
        session.save()

        return session

    def complete_session(self, session: TimeSession, notes: str | None = None) -> None:
        """Complete a work session.

        Args:
            session: Session to complete
            notes: Optional notes about the session
        """
        session.end_time = datetime.now()
        session.completed = True
        session.notes = notes
        session.save()

    def get_active_session(self) -> TimeSession | None:
        """Get the currently active session.

        Returns:
            Active session or None
        """
        sessions = TimeSession.get_recent(limit=1)
        if sessions and not sessions[0].completed:
            return sessions[0]
        return None

    def get_session_progress(self, session: TimeSession) -> dict:
        """Get progress information for a session.

        Args:
            session: Session to check

        Returns:
            Dict with elapsed, remaining, and percentage
        """
        now = datetime.now()
        elapsed = (now - session.start_time).total_seconds() / 60
        remaining = max(0, session.duration_minutes - elapsed)
        percentage = min(100, (elapsed / session.duration_minutes) * 100)

        return {
            "elapsed_minutes": int(elapsed),
            "remaining_minutes": int(remaining),
            "percentage": int(percentage),
            "is_overtime": elapsed > session.duration_minutes,
        }

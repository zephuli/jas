"""Desktop notifications for time manager."""

import subprocess
from datetime import datetime

from jas.config import get_config


def send_notification(title: str, message: str, urgency: str = "normal") -> bool:
    """Send a desktop notification.

    Args:
        title: Notification title
        message: Notification message
        urgency: Urgency level ('low', 'normal', 'critical')

    Returns:
        True if notification was sent successfully
    """
    config = get_config()

    # Check if notifications are enabled
    if not config.get("notifications.enabled", True):
        return False

    # Try notify-send (Linux)
    try:
        cmd = ["notify-send", "-u", urgency, title, message]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

    # Try osascript (macOS)
    try:
        script = f'display notification "{message}" with title "{title}"'
        subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

    return False


def notify_session_complete(session_type: str, title: str) -> None:
    """Notify that a work session has completed.

    Args:
        session_type: Type of session
        title: Session title
    """
    send_notification(
        "Session Complete",
        f"Your {session_type} session '{title}' has completed!",
        urgency="normal",
    )


def notify_session_overtime(title: str, overtime_minutes: int) -> None:
    """Notify that a session is running overtime.

    Args:
        title: Session title
        overtime_minutes: Minutes overtime
    """
    send_notification(
        "Session Overtime",
        f"Session '{title}' is {overtime_minutes} minutes over time",
        urgency="low",
    )


def notify_upcoming_meeting(title: str, minutes_until: int) -> None:
    """Notify about an upcoming meeting.

    Args:
        title: Meeting title
        minutes_until: Minutes until meeting starts
    """
    send_notification(
        "Upcoming Meeting",
        f"'{title}' starts in {minutes_until} minutes",
        urgency="critical",
    )


def notify_break_time() -> None:
    """Notify that it's time for a break."""
    send_notification(
        "Break Time",
        "Time to take a break! Stretch, hydrate, and rest your eyes.",
        urgency="normal",
    )


class NotificationManager:
    """Manages time-based notifications."""

    def __init__(self):
        """Initialize notification manager."""
        self.last_notification_time = None
        self.notified_sessions = set()

    def check_and_notify(self, scheduler) -> None:
        """Check for notification conditions and send notifications.

        Args:
            scheduler: Scheduler instance
        """
        now = datetime.now()

        # Don't send notifications too frequently (minimum 1 minute apart)
        if self.last_notification_time:
            if (now - self.last_notification_time).total_seconds() < 60:
                return

        # Check for active session completion
        active_session = scheduler.get_active_session()
        if active_session:
            progress = scheduler.get_session_progress(active_session)

            # Notify when session is complete (only once)
            if (
                progress["remaining_minutes"] == 0
                and active_session.id not in self.notified_sessions
            ):
                notify_session_complete(active_session.session_type, "Current session")
                self.notified_sessions.add(active_session.id)
                self.last_notification_time = now

        # Check for upcoming meetings
        next_event = scheduler.event_manager.get_next_event()
        if next_event:
            time_until = (next_event.start_time - now).total_seconds() / 60

            # Notify 10 minutes before meeting
            config = get_config()
            warning_minutes = config.get("time_manager.meeting_warning_minutes", 10)

            if 0 < time_until <= warning_minutes:
                notify_upcoming_meeting(next_event.title, int(time_until))
                self.last_notification_time = now

"""Infrastructure adapter implementing the NotificationPort via console output.

Another driven (secondary) adapter, easily replaceable with, e.g.,
an email or SMS gateway implementation without touching the core.
"""

from ports_repository import NotificationPort
from core_domain import User


class ConsoleNotificationAdapter(NotificationPort):
    """Notification adapter that prints messages to standard output."""

    def notify(self, user: User, message: str) -> None:
        print(f"[Notification to {user.email}]: {message}")
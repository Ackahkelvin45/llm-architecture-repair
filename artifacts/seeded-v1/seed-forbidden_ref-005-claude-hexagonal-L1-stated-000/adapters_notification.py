"""Notification adapter module.

Provides a concrete console-based implementation of NotificationPort.
"""

from ports_notification import NotificationPort
from core_domain import User


class ConsoleNotificationAdapter(NotificationPort):
    """Notification adapter that prints welcome messages to stdout.

    In a real system this could be replaced by an email/SMS adapter
    without requiring any change to the core service.
    """

    def send_welcome_message(self, user: User) -> None:
        """Print a welcome message for the given user."""
        print(f"[notification] Welcome, {user.username}! Your account ({user.email}) is ready.")
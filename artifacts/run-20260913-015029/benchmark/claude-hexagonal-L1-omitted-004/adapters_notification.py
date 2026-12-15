"""Adapters layer: concrete outbound adapter for notifications.

Implements NotificationPort by printing to the console. A production
system could swap this for an email or SMS adapter without changing
the core service.
"""

from core_domain import User
from ports_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Sends welcome notifications by printing to standard output."""

    def send_welcome_message(self, user: User) -> None:
        print(f"[Notification] Welcome, {user.username}! "
              f"A confirmation has been sent to {user.email}.")


class InMemoryNotificationAdapter(NotificationPort):
    """Collects sent notifications in memory instead of printing.

    Useful for testing scenarios where console output is undesirable.
    """

    def __init__(self):
        self.sent_messages = []

    def send_welcome_message(self, user: User) -> None:
        message = f"Welcome {user.username} <{user.email}>"
        self.sent_messages.append(message)
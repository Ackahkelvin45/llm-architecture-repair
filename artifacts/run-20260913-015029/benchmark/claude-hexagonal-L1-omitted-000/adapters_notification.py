"""Notification adapter for the Hexagonal Architecture example.

Implements the NotificationPort by printing messages to the console.
Could be replaced by an email/SMS adapter without changing the core.
"""

from core_domain import User
from ports_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """A driven (secondary) adapter that logs notifications to stdout."""

    def notify_registration(self, user: User) -> None:
        print(f"[notification] Welcome, {user.username}! "
              f"A confirmation was sent to {user.email}.")
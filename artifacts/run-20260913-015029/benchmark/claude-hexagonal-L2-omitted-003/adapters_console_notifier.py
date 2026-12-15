"""Notification adapter module.

Implements the NotificationPort by printing to the console. This
stands in for a real email/SMS/push notification adapter.
"""

from core_domain import User
from ports_registration import NotificationPort


class ConsoleNotifier(NotificationPort):
    """Sends registration notifications by printing to standard output."""

    def notify_registration(self, user: User) -> None:
        print(f"[notification] Welcome {user.username}! A confirmation was sent to {user.email}.")
"""Adapters layer: driven adapter providing notification delivery.

Implements NotificationPort by printing to the console. Could be swapped
for an email/SMS/queue-based implementation without touching the core.
"""

from core_domain import User
from ports_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Console-based implementation of NotificationPort."""

    def notify_registration(self, user: User) -> None:
        print(f"[notification] Welcome email queued for {user.email} "
              f"({user.summary()})")
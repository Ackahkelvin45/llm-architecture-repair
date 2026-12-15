"""Driven adapter: console-based implementation of the notification port."""

from core_domain import User
from ports_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Sends registration notifications by printing to the console.

    Represents an outbound adapter; could be replaced by an email or
    SMS adapter implementing the same NotificationPort interface.
    """

    def notify_registration(self, user: User) -> None:
        print(f"[Notification] Welcome {user.username}! A confirmation "
              f"was sent to {user.email}.")
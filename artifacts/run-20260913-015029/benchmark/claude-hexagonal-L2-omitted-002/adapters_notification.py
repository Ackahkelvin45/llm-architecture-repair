"""Adapters module: console-based implementation of the NotificationPort.

Another driven (secondary) adapter, providing a concrete side-effect
(printing to console) for the abstract notification port.
"""

from core_domain import User
from ports_user_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Notification adapter that prints registration events to stdout.

    In a production system this could be replaced by an email or SMS
    adapter that implements the same NotificationPort interface.
    """

    def notify_registration(self, user: User) -> None:
        print(f"[notification] Welcome {user.username}! A confirmation was sent to {user.email}.")
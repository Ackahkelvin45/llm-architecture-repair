"""Adapters layer: driven adapter implementing NotificationPort by
printing to the console. Could be replaced by an email/SMS/queue adapter."""

from core_domain import User
from ports_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Notification adapter that writes registration events to stdout."""

    def notify_registration(self, user: User) -> None:
        print(f"[notification] Welcome {user.username}! A confirmation was sent to {user.email}.")
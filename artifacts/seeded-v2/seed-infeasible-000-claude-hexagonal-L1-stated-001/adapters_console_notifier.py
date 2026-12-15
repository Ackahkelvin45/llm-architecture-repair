"""Adapters module - console notifier.

Implements the NotificationPort by simply printing messages to
standard output. A real system might send emails or push
notifications instead.
"""

from ports_repository import NotificationPort


class ConsoleNotifier(NotificationPort):
    """Notification adapter that writes messages to the console."""

    def send(self, email: str, message: str) -> None:
        print(f"[notification -> {email}] {message}")
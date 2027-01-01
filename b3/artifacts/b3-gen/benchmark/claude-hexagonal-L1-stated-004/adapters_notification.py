"""Driven adapter implementing NotificationPort via console output."""

from ports_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Prints welcome messages to stdout instead of sending real email."""

    def send_welcome_message(self, email: str, username: str):
        print(
            f"[notification] Welcome {username}! A confirmation was sent to {email}."
        )
"""Adapters layer: concrete infrastructure implementing the notification port."""

from core_domain import User
from ports_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """A driven adapter that "sends" notifications by printing to console.

    In a real system this could be replaced with an email/SMS adapter
    without any change to the core application logic.
    """

    def __init__(self):
        self.sent_log = []

    def send_welcome_message(self, user: User) -> None:
        message = f"Welcome, {user.username}! A confirmation was sent to {user.email.value}."
        self.sent_log.append(message)
        print(message)
"""Adapters module: console notification.

Implements the NotificationPort by printing messages to standard output.
This represents a driven (secondary) adapter used to deliver
notifications triggered by the application core.
"""

from ports_notification import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """A simple notification adapter that prints messages to the console."""

    def send_welcome_message(self, recipient_email: str, display_name: str) -> None:
        """Print a welcome message to standard output."""
        print(f"[notification] Welcome, {display_name}! A confirmation was sent to {recipient_email}.")


class InMemoryNotificationAdapter(NotificationPort):
    """A notification adapter that records messages instead of printing them.

    Handy for tests that want to assert on notification content without
    capturing stdout.
    """

    def __init__(self) -> None:
        self.sent_messages = []

    def send_welcome_message(self, recipient_email: str, display_name: str) -> None:
        """Record the welcome message instead of delivering it externally."""
        self.sent_messages.append((recipient_email, display_name))
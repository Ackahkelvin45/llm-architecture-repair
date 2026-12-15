"""Adapter layer: console-based notification adapter implementing NotificationPort.

Could be swapped for an SMTP, SMS gateway, or message-queue adapter without
any change to the application core.
"""

from ports_repository import NotificationPort


class ConsoleNotifier(NotificationPort):
    """Sends notifications by printing them to standard output.

    Intended for demonstration/testing purposes; implements the
    NotificationPort contract required by the application core.
    """

    def notify(self, recipient_email: str, message: str) -> None:
        print(f"[Notification to {recipient_email}]: {message}")
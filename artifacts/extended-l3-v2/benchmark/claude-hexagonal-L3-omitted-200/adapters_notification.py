"""Console-based notification adapter, standing in for email/SMS providers."""
from ports_notification import NotificationSender


class ConsoleNotificationSender(NotificationSender):
    """Writes notifications to standard output."""

    def send(self, recipient: str, subject: str, message: str) -> None:
        print(f"[notification -> {recipient}] {subject}: {message}")
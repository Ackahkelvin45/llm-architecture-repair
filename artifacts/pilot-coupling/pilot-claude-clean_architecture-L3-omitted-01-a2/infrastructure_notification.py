from application_interfaces import NotificationService


class ConsoleNotificationService(NotificationService):
    """Notification service implementation that writes messages to standard output."""

    def notify(self, recipient: str, message: str) -> None:
        """Prints the notification message addressed to the given recipient."""
        print(f"[notify -> {recipient}] {message}")
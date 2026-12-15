"""Console-based notification adapter implementing the notification port."""

from ports_notification import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Sends notifications by printing them to the console.

    Stands in for a real email/SMS/push notification service.
    """

    def __init__(self):
        self._sent_messages = []

    def notify(self, customer_id: str, message: str) -> None:
        """Print and record the notification message."""
        formatted = f"[notify customer={customer_id}] {message}"
        self._sent_messages.append(formatted)
        print(formatted)

    def history(self):
        """Return all messages sent so far (useful for testing)."""
        return list(self._sent_messages)
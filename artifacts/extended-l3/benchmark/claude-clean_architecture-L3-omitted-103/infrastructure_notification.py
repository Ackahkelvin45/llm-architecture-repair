"""Infrastructure implementation of the notification service port."""
from application_interfaces import NotificationService


class ConsoleNotificationService(NotificationService):
    """Notification service implementation that prints messages to the console."""

    def notify(self, customer_id, message):
        print(f"[notification -> {customer_id}] {message}")
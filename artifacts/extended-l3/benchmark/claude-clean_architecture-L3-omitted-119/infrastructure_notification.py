from application_interfaces import NotificationService


class ConsoleNotificationService(NotificationService):
    """Notification service implementation that writes messages to the console."""

    def notify(self, customer_id, message):
        print(f"[Notification to {customer_id}]: {message}")
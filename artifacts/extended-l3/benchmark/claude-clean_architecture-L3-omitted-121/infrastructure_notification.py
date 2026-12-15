from application_ports import NotificationService


class ConsoleNotificationService(NotificationService):
    """Notification service implementation that writes messages to standard output."""

    def notify(self, customer_id, message):
        print(f"[notification -> {customer_id}] {message}")
from application_interfaces import NotificationService


class ConsoleNotificationService(NotificationService):
    """Notification adapter that prints order confirmations to the console."""

    def notify_order_placed(self, customer, order):
        print(
            f"[notification] Dear {customer.name}, your order {order.order_id} "
            f"has been placed with status {order.status}."
        )
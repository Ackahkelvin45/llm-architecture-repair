from application_ports import NotificationService


class ConsoleNotificationService(NotificationService):
    """Notification service implementation that writes events to standard output."""

    def notify_order_placed(self, order) -> None:
        print(f"[NOTIFY] Order {order.order_id} placed for customer {order.customer_id}")

    def notify_order_cancelled(self, order) -> None:
        print(f"[NOTIFY] Order {order.order_id} cancelled")
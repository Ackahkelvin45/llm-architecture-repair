from application_interfaces import NotificationServiceInterface


class ConsoleNotificationService(NotificationServiceInterface):
    """Simple notification service implementation that prints messages to the console."""

    def notify_order_placed(self, customer_id: str, order_id: str) -> None:
        print(f"[notification] Order {order_id} placed for customer {customer_id}")

    def notify_order_paid(self, customer_id: str, order_id: str) -> None:
        print(f"[notification] Order {order_id} paid by customer {customer_id}")
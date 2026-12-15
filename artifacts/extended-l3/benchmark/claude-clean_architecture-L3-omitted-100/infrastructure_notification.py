from application_ports import NotificationPort


class ConsoleNotificationService(NotificationPort):
    """Notification service implementation that writes order confirmations to the console."""

    def notify_order_placed(self, order):
        print(
            f"[Notification] Order {order.order_id} placed for customer "
            f"{order.customer.name}, status={order.status}"
        )
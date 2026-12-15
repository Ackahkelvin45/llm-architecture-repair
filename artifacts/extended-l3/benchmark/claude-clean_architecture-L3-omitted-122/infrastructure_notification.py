"""Concrete notification gateway implementations."""

from application_interfaces import NotificationGateway


class ConsoleNotificationGateway(NotificationGateway):
    """Notification gateway implementation that writes order events to the console."""

    def notify_order_placed(self, order, customer):
        print(
            f"[NOTIFY] Order {order.order_id} placed for customer {customer.name} "
            f"({customer.email}) - total {order.total()}"
        )
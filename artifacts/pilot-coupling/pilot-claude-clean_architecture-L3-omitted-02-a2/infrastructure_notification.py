from application_interfaces import NotificationGateway


class ConsoleNotificationGateway(NotificationGateway):
    """Concrete NotificationGateway implementation that prints to the console."""

    def notify_order_placed(self, order, customer):
        print(
            f"[notification] Order {order.order_id} placed for {customer.name} "
            f"({customer.email}); total={order.total()}"
        )

    def notify_order_cancelled(self, order, customer):
        name = customer.name if customer else "unknown"
        print(f"[notification] Order {order.order_id} cancelled for {name}")
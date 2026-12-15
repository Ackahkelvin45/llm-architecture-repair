"""Driven adapter implementing NotificationPort by printing to the console."""

from ports_notification import NotificationPort


class ConsoleEmailNotifier(NotificationPort):
    """Simulates sending emails by writing messages to standard output."""

    def notify_order_placed(self, order):
        """Print a message representing an order-placed email."""
        print(
            f"[EMAIL] Order {order.id} placed for customer "
            f"{order.customer_id}, total={order.total_amount()}"
        )

    def notify_order_cancelled(self, order):
        """Print a message representing an order-cancelled email."""
        print(f"[EMAIL] Order {order.id} cancelled for customer {order.customer_id}")
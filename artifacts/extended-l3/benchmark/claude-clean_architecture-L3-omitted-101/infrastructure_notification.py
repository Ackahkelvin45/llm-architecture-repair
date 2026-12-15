"""Concrete notification gateway implementations."""

from application_interfaces import NotificationGateway


class ConsoleNotificationGateway(NotificationGateway):
    """Notifies about order events by printing to standard output.

    A production system might replace this with an email or message
    queue based implementation without affecting the application layer.
    """

    def notify_order_placed(self, order) -> None:
        total = order.total()
        print(
            f"[notification] Order {order.order_id} for customer "
            f"{order.customer_id} confirmed. Total: "
            f"{total.amount_cents / 100:.2f} {total.currency}"
        )
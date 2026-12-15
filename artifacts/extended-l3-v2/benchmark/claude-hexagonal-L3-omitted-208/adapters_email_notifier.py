"""Adapter implementing the NotificationPort by simulating email delivery
via console output."""

from core_domain import Order
from ports_notifications import NotificationPort


class ConsoleEmailNotifier(NotificationPort):
    """Adapter that simulates sending email notifications by printing them
    to the console."""

    def notify_order_confirmed(self, order: Order) -> None:
        print(
            f"[EMAIL] Order {order.order_id} confirmed. "
            f"Total charged: {order.total_amount}"
        )

    def notify_order_rejected(self, order: Order, reason: str) -> None:
        print(f"[EMAIL] Order {order.order_id} rejected: {reason}")
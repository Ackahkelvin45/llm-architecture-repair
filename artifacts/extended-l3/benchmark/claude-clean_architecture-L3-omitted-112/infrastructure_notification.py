"""Concrete infrastructure adapters for notifications and id generation."""
import itertools

from domain_entity import Order
from application_interfaces import NotificationService, IdGenerator


class ConsoleNotificationService(NotificationService):
    """Notification adapter that prints order events to standard output."""

    def notify_order_placed(self, order: Order) -> None:
        print(f"[notification] Order {order.order_id} placed for "
              f"customer {order.customer.customer_id}, total={order.total().amount}")

    def notify_order_cancelled(self, order: Order) -> None:
        print(f"[notification] Order {order.order_id} was cancelled")


class SequentialIdGenerator(IdGenerator):
    """Id generator producing predictable sequential identifiers."""

    def __init__(self):
        self._counters = {}
        self._lock_counter = itertools.count(start=1)

    def next_id(self, prefix: str) -> str:
        sequence = next(self._lock_counter)
        return f"{prefix}-{sequence:06d}"
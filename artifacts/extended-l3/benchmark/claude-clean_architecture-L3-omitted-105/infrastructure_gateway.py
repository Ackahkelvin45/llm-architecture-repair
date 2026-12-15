import itertools
from application_interfaces import IdGenerator, NotificationGateway


class SequentialIdGenerator(IdGenerator):
    """Generates sequential unique identifiers, e.g. order IDs."""

    def __init__(self, prefix="ORD"):
        self._prefix = prefix
        self._counter = itertools.count(1)

    def next_id(self) -> str:
        return f"{self._prefix}-{next(self._counter):06d}"


class ConsoleNotificationGateway(NotificationGateway):
    """Sends order notifications by printing them to the console."""

    def notify_order_placed(self, order):
        print(f"[NOTIFY] Order {order.order_id} placed for customer {order.customer_id}")

    def notify_order_cancelled(self, order):
        print(f"[NOTIFY] Order {order.order_id} cancelled for customer {order.customer_id}")
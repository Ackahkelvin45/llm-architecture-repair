"""Infrastructure implementations of application-layer gateway interfaces."""

from application_interfaces import NotificationGateway, IdGenerator


class ConsoleNotificationGateway(NotificationGateway):
    """Notification gateway implementation that prints notifications to the console."""

    def notify_order_placed(self, order):
        print(
            f"[Notification] Order '{order.order_id}' placed for "
            f"customer '{order.customer_id}'."
        )

    def notify_order_cancelled(self, order):
        print(f"[Notification] Order '{order.order_id}' was cancelled.")


class SequentialIdGenerator(IdGenerator):
    """Id generator implementation that produces sequential prefixed identifiers."""

    def __init__(self, prefix: str = "ORD"):
        self._prefix = prefix
        self._counter = 0

    def next_id(self):
        self._counter += 1
        return f"{self._prefix}-{self._counter:05d}"
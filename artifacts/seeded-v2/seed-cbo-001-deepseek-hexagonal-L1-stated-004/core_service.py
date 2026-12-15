"""Business logic for placing orders.

The OrderService holds the use-case logic and depends only on the port
interfaces (dependency inversion), never on concrete adapters. The core must
not import adapters.
"""

from ports_repository import OrderRepositoryPort, NotificationPort
from core_entity import Order, OrderLine


class OrderService:
    """Application core implementing the place-order use case."""

    def __init__(self, repository: OrderRepositoryPort,
                 notifier: NotificationPort) -> None:
        self._repository = repository
        self._notifier = notifier

    def place_order(self, customer: str, items):
        """Create, persist and confirm an order from raw item tuples.

        Each item is a (product, quantity, unit_price) tuple.
        Returns the confirmed Order.
        """
        if not customer:
            raise ValueError("customer is required")
        if not items:
            raise ValueError("at least one item is required")

        order = Order(self._repository.next_id(), customer)
        for product, quantity, unit_price in items:
            order.add_line(OrderLine(product, quantity, unit_price))

        order.confirm()
        self._repository.save(order)
        self._notifier.notify_customer(
            customer, f"Order {order.order_id} confirmed, total={order.total()}"
        )
        return order

    def get_order(self, order_id: int):
        """Return a previously placed order by identifier."""
        return self._repository.get(order_id)

    def list_orders(self):
        """Return all placed orders."""
        return self._repository.list_all()
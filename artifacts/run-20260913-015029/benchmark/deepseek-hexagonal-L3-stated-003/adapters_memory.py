"""Adapter layer: in-memory implementations of core-defined ports."""

from core_order import Order, OrderRepositoryPort


class InMemoryOrderStore(OrderRepositoryPort):
    """An in-memory order repository.

    properties: stateful
    """

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}
        self._counter = 0

    def save(self, order: Order) -> None:
        """Store the order in memory."""
        self._orders[order.order_id] = order

    def find(self, order_id: str) -> Order | None:
        """Return a stored order, if present."""
        return self._orders.get(order_id)

    def next_id(self) -> str:
        """Allocate a sequential order id."""
        self._counter += 1
        return f"ORD-{self._counter:04d}"
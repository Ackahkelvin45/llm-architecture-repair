"""Driven adapter: in-memory persistence implementing OrderRepositoryPort."""

from core_entities import Order


class InMemoryOrderRepository:
    """A simple in-memory order repository keyed by order id."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist the order in memory."""
        self._orders[order.order_id] = order

    def find_by_id(self, order_id: str) -> Order | None:
        """Return the stored order, or None if it does not exist."""
        return self._orders.get(order_id)
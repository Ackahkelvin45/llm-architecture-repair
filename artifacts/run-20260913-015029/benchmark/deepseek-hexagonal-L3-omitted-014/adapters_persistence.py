"""Outbound adapter: an in-memory implementation of the repository port."""

from core_order import Order
from ports_interface import OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """Stores orders in a dict, useful for tests and local runs."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}
        self._counter = 0

    def save(self, order: Order) -> str:
        """Assign a sequential id and store the order."""
        self._counter += 1
        order_id = f"ORD-{self._counter:04d}"
        self._orders[order_id] = order
        return order_id

    def get(self, order_id: str) -> Order:
        """Fetch a previously stored order."""
        return self._orders[order_id]
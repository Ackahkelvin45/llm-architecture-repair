"""In-memory persistence adapter (stateful)."""

from core_repository import OrderRepository
from core_domain import Order


class InMemoryOrderRepository(OrderRepository):
    """Stateful adapter that stores orders in an in-memory dictionary.

    This adapter depends only on the core-defined OrderRepository
    interface and does not import the ports layer directly.

    properties: stateful
    """

    def __init__(self):
        self._storage = {}

    def save(self, order: Order) -> None:
        self._storage[order.order_id] = order

    def get(self, order_id: str) -> Order:
        return self._storage.get(order_id)

    def list_all(self):
        return list(self._storage.values())
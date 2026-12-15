"""In-memory persistence adapter implementing the order repository interface."""

from domain_repository import OrderRepositoryInterface
from domain_entity import Order


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Stores orders in a process-local dictionary; suitable for tests and demos."""

    def __init__(self):
        self._storage = {}

    def save(self, order: Order) -> None:
        self._storage[order.order_id] = order

    def get_by_id(self, order_id: str) -> Order:
        if order_id not in self._storage:
            raise KeyError(f"Order {order_id} not found")
        return self._storage[order_id]
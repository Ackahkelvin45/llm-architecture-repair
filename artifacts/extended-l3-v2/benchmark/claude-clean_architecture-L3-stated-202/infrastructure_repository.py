"""In-memory persistence adapter implementing the order repository port."""

from domain_repository import OrderRepositoryInterface
from domain_entity import Order


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Concrete repository that stores orders in a process-local dictionary."""

    def __init__(self):
        self._store = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def get(self, order_id: str) -> Order:
        if order_id not in self._store:
            raise KeyError(f"Order {order_id} not found")
        return self._store[order_id]
"""Infrastructure module providing an in-memory OrderRepository implementation."""

from domain_repository import OrderRepository
from domain_entities import Order


class InMemoryOrderRepository(OrderRepository):
    """Concrete in-memory implementation of the OrderRepository interface,
    used for demonstration and testing purposes."""

    def __init__(self):
        self._store = {}
        self._counter = 0

    def next_identity(self):
        self._counter += 1
        return f"ORDER-{self._counter}"

    def get(self, order_id) -> Order:
        return self._store.get(order_id)

    def save(self, order: Order):
        self._store[order.order_id] = order
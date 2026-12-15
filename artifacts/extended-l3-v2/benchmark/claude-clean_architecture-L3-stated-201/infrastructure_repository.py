from domain_repositories import OrderRepositoryInterface
from domain_entities import Order


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Concrete in-memory persistence adapter for orders."""

    def __init__(self):
        self._store = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def get_by_id(self, order_id):
        return self._store.get(order_id)
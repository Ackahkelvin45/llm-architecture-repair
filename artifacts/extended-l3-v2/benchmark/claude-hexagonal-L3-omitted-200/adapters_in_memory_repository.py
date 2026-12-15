"""In-memory adapter implementing the OrderRepository port, useful for tests/demo."""
from typing import Dict, List
from core_domain import Order
from ports_order_repository import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """Stores orders in a process-local dictionary."""

    def __init__(self):
        self._storage: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._storage[order.order_id] = order

    def get(self, order_id: str) -> Order:
        return self._storage[order_id]

    def list_all(self) -> List[Order]:
        return list(self._storage.values())
"""Infrastructure layer: in-memory adapter implementing the persistence port."""

from typing import Dict, List

from domain_entity import Order, DomainError
from application_service import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """A dict-backed OrderRepository used for local development and testing."""

    def __init__(self) -> None:
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store a deep-ish copy of the order keyed by its identifier."""
        snapshot = Order(order_id=order.order_id,
                         customer_id=order.customer_id,
                         lines=list(order.lines),
                         placed=order.placed)
        self._store[order.order_id] = snapshot

    def get(self, order_id: str) -> Order:
        """Return the working order for the given identifier."""
        if order_id not in self._store:
            raise DomainError(f"Order {order_id!r} not found")
        return self._store[order_id]

    def list_order_ids(self) -> List[str]:
        """Return all known order identifiers."""
        return list(self._store.keys())
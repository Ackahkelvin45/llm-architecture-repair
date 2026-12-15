"""Stateful driven adapter providing in-memory order persistence.

This adapter implements the core-defined OrderRepositoryInterface
directly and does NOT import the ports layer, satisfying the constraint
that stateful adapters depend only on core-defined interfaces.
"""

from typing import Dict, Optional

from core_repository import OrderRepositoryInterface
from core_domain import Order


class InMemoryOrderRepository(OrderRepositoryInterface):
    """An in-memory implementation of the order repository.

    properties: stateful
    """

    def __init__(self):
        self._store: Dict[str, Order] = {}
        self._counter = 0

    def next_identity(self) -> str:
        self._counter += 1
        return f"ORD-{self._counter:06d}"

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        return self._store.get(order_id)

    def all_orders(self):
        """Return all stored orders (helper for inspection/testing)."""
        return list(self._store.values())
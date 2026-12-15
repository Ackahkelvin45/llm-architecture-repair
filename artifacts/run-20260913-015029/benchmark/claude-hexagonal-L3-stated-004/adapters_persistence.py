"""Stateful persistence adapter.

This adapter holds mutable in-memory state, therefore it carries the
'stateful' property. Per the architectural rules, it must depend only
on core-defined interfaces (core_repository) and must not import the
ports layer directly.
"""

from typing import Dict, List, Optional

from core_repository import OrderRepository
from core_domain import Order


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the core OrderRepository interface.

    properties: stateful
    """

    def __init__(self):
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        return self._store.get(order_id)

    def list_all(self) -> List[Order]:
        return list(self._store.values())
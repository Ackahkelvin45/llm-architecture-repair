"""Stateful persistence adapter implementing the core repository interface.

This adapter depends only on the core-defined OrderRepository interface and
does not import anything from the ports layer.
"""
from typing import Dict, Optional, List

from core_domain import Order
from core_repository import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """Stateful in-memory adapter storing orders.

    properties: stateful
    """

    def __init__(self):
        self._storage: Dict[int, Order] = {}

    def save(self, order: Order) -> None:
        self._storage[order.order_id] = order

    def get(self, order_id: int) -> Optional[Order]:
        return self._storage.get(order_id)

    def list_all(self) -> List[Order]:
        return list(self._storage.values())
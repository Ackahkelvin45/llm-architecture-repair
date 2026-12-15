"""Adapters layer: a stateful, in-memory persistence adapter.

This module implements the OrderRepository interface declared inside
core_domain directly. It does NOT import the ports layer, satisfying
the rule that a stateful adapter depends only on core-defined
interfaces."""

from typing import Dict, List, Optional
from core_domain import Order, OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """A simple in-memory implementation of OrderRepository.

    Holds all orders in a private dictionary for the lifetime of the
    process, making this adapter inherently stateful.

    properties: stateful
    """

    def __init__(self):
        self._storage: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._storage[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        return self._storage.get(order_id)

    def list_all(self) -> List[Order]:
        return list(self._storage.values())
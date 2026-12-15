"""Adapters module - in-memory persistence adapter.

This is a stateful, driven adapter. It implements the core-defined
OrderRepository interface directly and therefore does NOT import the
ports layer at all, satisfying the hexagonal constraint that a stateful
adapter depends only on core-defined interfaces.
"""

from typing import Optional

from core_domain import Order
from core_service import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """A simple in-memory implementation of OrderRepository.

    properties: stateful
    """

    def __init__(self):
        self._orders = {}

    def save(self, order: Order) -> None:
        """Store the order in the internal dictionary, keyed by id."""
        self._orders[order.order_id] = order

    def find_by_id(self, order_id: int) -> Optional[Order]:
        """Return the order matching order_id, or None."""
        return self._orders.get(order_id)

    def find_all(self) -> list:
        """Return all orders currently held in memory."""
        return list(self._orders.values())
"""Stateful infrastructure adapter module.

Provides an in-memory implementation of the core-defined
OrderRepository interface. Because this adapter is stateful, it must
depend only on the core-defined interface (core_domain.OrderRepository)
and must not import the ports layer directly.
"""

from typing import Dict, List

from core_domain import Order, OrderRepository, OrderNotFoundError


class InMemoryOrderRepository(OrderRepository):
    """In-memory, dictionary-backed order repository.

    This adapter keeps mutable state (the orders dict) across calls,
    which is why it is explicitly declared stateful.

    properties: stateful
    """

    def __init__(self):
        self._orders: Dict[int, Order] = {}

    def save(self, order: Order) -> Order:
        self._orders[order.order_id] = order
        return order

    def get(self, order_id: int) -> Order:
        try:
            return self._orders[order_id]
        except KeyError as exc:
            raise OrderNotFoundError(f"Order {order_id} not found") from exc

    def list_all(self) -> List[Order]:
        return list(self._orders.values())
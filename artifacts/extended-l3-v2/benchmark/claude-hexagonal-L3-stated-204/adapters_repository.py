"""Stateful persistence adapter storing orders in process memory."""

from typing import Dict, List, Optional

from core_domain import Order, OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """
    In-memory implementation of the core OrderRepository interface.

    properties: stateful
    """

    def __init__(self):
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        return self._orders.get(order_id)

    def list_all(self) -> List[Order]:
        return list(self._orders.values())
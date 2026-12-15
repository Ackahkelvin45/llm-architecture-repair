"""
Infrastructure layer: in-memory persistence implementation.
Implements an application outbound port.
"""

from application_port import OrderRepository
from domain_entity import Order


class InMemoryOrderRepository(OrderRepository):
    """
    A simple in-memory order store.
    properties: transactional
    """

    def __init__(self):
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)
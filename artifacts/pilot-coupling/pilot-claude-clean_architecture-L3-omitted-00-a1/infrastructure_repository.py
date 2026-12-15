"""In-memory infrastructure implementation of the OrderRepository port."""

from itertools import count
from typing import Dict, Optional

from domain_entity import Order
from domain_repository import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """Stores Order aggregates in a process-local dictionary.

    Suitable for tests and demos; a production system would swap this
    for a SQL or NoSQL backed implementation without touching the
    application or domain layers.
    """

    def __init__(self):
        self._orders: Dict[str, Order] = {}
        self._id_counter = count(start=1)

    def next_id(self) -> str:
        return f"ORD-{next(self._id_counter):06d}"

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._orders.get(order_id)
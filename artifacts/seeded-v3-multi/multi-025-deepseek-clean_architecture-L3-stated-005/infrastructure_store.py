"""
Infrastructure layer: concrete adapters for outbound ports.

Implements domain ports using in-memory storage. Imported only by the
composition root, never by application or presentation.

properties: external
"""

from typing import Dict, List

from domain_entity import Order
from domain_gateway import EventPublisher, OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the order repository port.

    properties: external
    """

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def find(self, order_id: str) -> Order:
        if order_id not in self._orders:
            raise KeyError(f"order {order_id} not found")
        return self._orders[order_id]

    def find_all(self) -> List[Order]:
        return list(self._orders.values())


class LoggingEventPublisher(EventPublisher):
    """Event publisher that simply records published events.

    properties: external
    """

    def __init__(self) -> None:
        self.events: List[dict] = []

    def publish(self, event_name: str, payload: dict) -> None:
        self.events.append({"name": event_name, "payload": payload})
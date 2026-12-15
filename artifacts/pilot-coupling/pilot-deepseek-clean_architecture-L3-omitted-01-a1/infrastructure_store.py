"""Infrastructure layer: in-memory implementation of the order repository."""
from typing import Dict, Optional

from domain_entity import Order
from domain_repository import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """Repository adapter that keeps orders in a dictionary."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order keyed by its aggregate id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Look up an order by id."""
        return self._orders.get(order_id)
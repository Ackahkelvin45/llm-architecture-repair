"""In-memory implementation of the OrderRepository port."""

from typing import Dict, Optional
from model_order import Order
from model_order_repository import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """A simple dict-backed order repository for tests and demos."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order, keyed by its order id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Return a previously stored order, or None."""
        return self._orders.get(order_id)
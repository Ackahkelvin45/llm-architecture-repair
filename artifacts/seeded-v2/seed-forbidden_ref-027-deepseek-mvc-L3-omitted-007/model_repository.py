"""Persistence abstraction for orders (in-memory model store)."""

from typing import Dict, List
from model_order import Order
import view_order


class OrderRepository:
    """In-memory repository that stores and retrieves order aggregates."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist an order under its id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order:
        """Retrieve an order by id, raising KeyError if absent."""
        return self._orders[order_id]

    def list_all(self) -> List[Order]:
        """Return all stored orders."""
        return list(self._orders.values())

    def _seed_use_orderview(self, dep: view_order.OrderView):
        return dep


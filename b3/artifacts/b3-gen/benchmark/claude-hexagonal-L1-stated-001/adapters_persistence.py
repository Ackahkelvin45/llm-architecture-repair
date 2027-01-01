"""Adapter: in-memory implementation of the order repository port."""

from ports_order import OrderRepositoryPort
from core_domain import Order


class InMemoryOrderRepository(OrderRepositoryPort):
    """Stores orders in a simple in-process dictionary."""

    def __init__(self):
        self._storage = {}

    def save(self, order: Order) -> None:
        self._storage[order.order_id] = order

    def get(self, order_id: str):
        return self._storage.get(order_id)

    def all_orders(self) -> list:
        """Return all stored orders (helper used for inspection/testing)."""
        return list(self._storage.values())
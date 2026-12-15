"""Persistence abstraction for orders."""

from typing import Dict, Optional

from model_order import Order


class OrderRepository:
    """In-memory store responsible for persisting and retrieving orders."""

    def __init__(self) -> None:
        """Initialise an empty in-memory order store."""
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the given order, replacing any prior version."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Return the order with the given id, or None if absent."""
        return self._orders.get(order_id)

    def all(self) -> list:
        """Return all stored orders as a list."""
        return list(self._orders.values())
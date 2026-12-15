"""Persistence abstraction for orders.

Declares the repository contract and provides an in-memory implementation
so the application can run without a database. Real storage engines would
implement the same protocol.
"""

from typing import Dict, List, Optional, Protocol

from model_order import Order


class OrderRepository(Protocol):
    """Interface every order storage backend must satisfy."""

    def save(self, order: Order) -> None:
        """Persist an order, creating or updating it."""
        ...

    def get(self, order_id: str) -> Optional[Order]:
        """Return the order with the given id, or None."""
        ...

    def list_all(self) -> List[Order]:
        """Return every stored order."""
        ...


class InMemoryOrderRepository:
    """A dictionary-backed implementation of OrderRepository.

    Suitable for tests and local runs. Holds orders in memory for the
    lifetime of the process.
    """

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order, overwriting any existing entry with the same id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Return the stored order or None when absent."""
        return self._orders.get(order_id)

    def list_all(self) -> List[Order]:
        """Return all stored orders as a list."""
        return list(self._orders.values())
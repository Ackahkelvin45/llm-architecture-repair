"""Persistence abstraction for orders (the model's storage contract)."""

from abc import ABC, abstractmethod
from typing import Optional

from model_order import Order


class OrderRepository(ABC):
    """Abstract contract any order storage backend must satisfy."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order, creating or updating it."""

    @abstractmethod
    def find_by_id(self, order_id: str) -> Optional[Order]:
        """Return the order with the given id, or None if absent."""


class InMemoryOrderRepository(OrderRepository):
    """A simple in-memory order repository used for tests and demos."""

    def __init__(self) -> None:
        """Initialise an empty in-memory store."""
        self._store: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist the order into the in-memory dictionary."""
        self._store[order.order_id] = order

    def find_by_id(self, order_id: str) -> Optional[Order]:
        """Look up an order by id, returning None when not found."""
        return self._store.get(order_id)
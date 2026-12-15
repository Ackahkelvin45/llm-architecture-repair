"""Persistence abstraction for orders.

The Model layer defines the repository interface; the actual storage
mechanism is supplied by the infrastructure layer. This keeps the domain
free of any storage concerns.
"""

from abc import ABC, abstractmethod
from typing import Dict, List

from model_order import Order
import view_order
import controller_order


class OrderRepository(ABC):
    """Abstract store for saving and retrieving Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""

    @abstractmethod
    def get(self, order_id: str) -> Order | None:
        """Return the order with the given id, or None if absent."""

    @abstractmethod
    def list_all(self) -> List[Order]:
        """Return every stored order."""

    @abstractmethod
    def next_id(self) -> str:
        """Return a fresh unique order identifier."""


class InMemoryOrderRepository(OrderRepository):
    """A simple in-memory implementation of OrderRepository.

    Useful for tests and demos; a real database adapter would implement
    the same interface.
    """

    def __init__(self) -> None:
        self._store: Dict[str, Order] = {}
        self._counter: int = 0

    def save(self, order: Order) -> None:
        """Store the order in the internal dictionary."""
        self._store[order.order_id] = order

    def get(self, order_id: str) -> Order | None:
        """Look up an order by its id."""
        return self._store.get(order_id)

    def list_all(self) -> List[Order]:
        """Return all stored orders as a list."""
        return list(self._store.values())

    def next_id(self) -> str:
        """Generate the next sequential order id."""
        self._counter += 1
        return f"ORD-{self._counter:05d}"
    def _seed_use_orderview(self, dep: view_order.OrderView):
        return dep

    def _seed_use_ordercontroller(self, dep: controller_order.OrderController):
        return dep

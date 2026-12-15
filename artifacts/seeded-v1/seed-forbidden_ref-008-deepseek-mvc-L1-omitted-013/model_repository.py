"""Repository model: persistence contract for orders.

Declares the abstract storage interface the model layer depends on, so that
the business logic never cites a concrete database.
"""

from abc import ABC, abstractmethod
from typing import Optional

from model_order import Order


class OrderRepository(ABC):
    """Abstract persistence boundary for Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Return the order with the given id, or None if absent."""
        raise NotImplementedError


class InMemoryOrderRepository(OrderRepository):
    """A trivial in-memory implementation used for demos and tests."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order in a dict keyed by its id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Look up an order by id."""
        return self._orders.get(order_id)
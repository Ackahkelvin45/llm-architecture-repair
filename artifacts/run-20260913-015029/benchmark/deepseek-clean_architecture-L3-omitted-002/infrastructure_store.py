"""Infrastructure layer providing an in-memory order repository."""

from typing import Dict, List

from domain_order import Order


class OrderRepository:
    """Abstract persistence interface for order aggregates."""

    def save(self, order: Order) -> None:
        """Persist the supplied order."""
        raise NotImplementedError

    def count(self) -> int:
        """Return the number of stored orders."""
        raise NotImplementedError

    def list_all(self) -> List[Order]:
        """Return every stored order."""
        raise NotImplementedError


class InMemoryOrderRepository(OrderRepository):
    """Concrete repository keeping orders in a process-local dictionary."""

    def __init__(self) -> None:
        """Initialise an empty order store."""
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store or replace the order keyed by its identifier."""
        self._store[order.order_id] = order

    def count(self) -> int:
        """Return the current number of stored orders."""
        return len(self._store)

    def list_all(self) -> List[Order]:
        """Return stored orders as a list."""
        return list(self._store.values())
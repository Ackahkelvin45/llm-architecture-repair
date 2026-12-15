"""Driven (outbound) adapters implementing the repository ports."""

from typing import Dict, List, Optional

from ports_repository import OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """A dictionary-backed order repository used for development and tests."""

    def __init__(self) -> None:
        self._store: Dict[str, object] = {}

    def save(self, order) -> None:
        """Store the order keyed by its identifier."""
        self._store[order.order_id] = order

    def find_by_id(self, order_id: str) -> Optional[object]:
        """Look up an order by identifier."""
        return self._store.get(order_id)

    def list_all(self) -> List[object]:
        """Return all stored orders."""
        return list(self._store.values())
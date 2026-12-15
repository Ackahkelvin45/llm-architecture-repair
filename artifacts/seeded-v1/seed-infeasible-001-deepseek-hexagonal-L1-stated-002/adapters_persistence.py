"""Driven adapters: in-memory implementations of the persistence ports."""

from typing import Any, Dict

from ports_interfaces import OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """An in-memory order repository suitable for tests and demos."""

    def __init__(self) -> None:
        """Initialize an empty store keyed by order id."""
        self._store: Dict[str, Dict[str, Any]] = {}

    def save(self, order_snapshot: Dict[str, Any]) -> None:
        """Store the given order snapshot under its order id."""
        self._store[order_snapshot["order_id"]] = dict(order_snapshot)

    def find_by_id(self, order_id: str) -> Dict[str, Any] | None:
        """Return a copy of a stored snapshot, or None when absent."""
        snapshot = self._store.get(order_id)
        return dict(snapshot) if snapshot is not None else None

    def all_orders(self) -> Dict[str, Dict[str, Any]]:
        """Return copies of every stored snapshot, for inspection."""
        return {oid: dict(snap) for oid, snap in self._store.items()}
"""Driven adapters backed by in-memory state.

These adapters depend only on core-defined interfaces (plain callables),
never on the ports module, to satisfy the stateful-adapter constraint.
"""

from __future__ import annotations

import itertools


class InMemoryStockReserver:
    """Reserves stock from a dictionary, decrementing available counts.

    properties: stateful
    """

    def __init__(self, initial_stock: dict[str, int]) -> None:
        """Seed the reserver with the given sku -> quantity mapping."""
        self._stock: dict[str, int] = dict(initial_stock)

    def reserve(self, sku: str, quantity: int) -> bool:
        """Reserve the requested quantity if available."""
        available = self._stock.get(sku, 0)
        if available < quantity:
            return False
        self._stock[sku] = available - quantity
        return True

    def available(self, sku: str) -> int:
        """Return remaining stock for a sku."""
        return self._stock.get(sku, 0)


class InMemoryCustomerNotifier:
    """Records notifications in a list for later inspection.

    properties: stateful
    """

    def __init__(self) -> None:
        """Start with an empty notification log."""
        self.sent: list[tuple[str, str]] = []

    def notify(self, customer_id: str, message: str) -> None:
        """Record a customer notification."""
        self.sent.append((customer_id, message))


class SequentialIdGenerator:
    """Generates identifiers using a monotonic counter.

    properties: stateful
    """

    def __init__(self, prefix: str = "ORD") -> None:
        """Configure the id prefix."""
        self._prefix = prefix
        self._counter = itertools.count(1)

    def new_id(self) -> str:
        """Return the next identifier."""
        return f"{self._prefix}-{next(self._counter):05d}"
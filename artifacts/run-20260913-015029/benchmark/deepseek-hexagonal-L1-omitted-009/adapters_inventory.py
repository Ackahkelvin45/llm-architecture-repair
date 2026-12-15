"""Driven adapter providing an in-memory inventory implementation.

Implements the ``InventoryPort`` so the domain can check and reserve stock
without knowing anything about the underlying storage.
"""

from ports_driven import InventoryPort


class InMemoryInventoryAdapter(InventoryPort):
    """A dictionary-backed implementation of the inventory port."""

    def __init__(self, stock=None) -> None:
        self._stock = dict(stock or {})

    def get_available_quantity(self, sku: str) -> int:
        """Return the currently available (unreserved) quantity for ``sku``."""
        return self._stock.get(sku, 0)

    def reserve_stock(self, sku: str, quantity: int) -> None:
        """Decrement available stock for ``sku`` by ``quantity``."""
        available = self._stock.get(sku, 0)
        if available < quantity:
            raise ValueError(f"Cannot reserve {quantity} of {sku!r}; only {available} left")
        self._stock[sku] = available - quantity
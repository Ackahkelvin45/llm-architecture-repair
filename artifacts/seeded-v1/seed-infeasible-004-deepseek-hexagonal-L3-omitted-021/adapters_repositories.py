"""Outbound adapters implementing the persistence and pricing ports.

These are plain in-memory implementations suitable for tests and demos.
"""

from ports_interfaces import (
    InventoryPort,
    OrderRepositoryPort,
    PricingPort,
)


class InMemoryOrderRepository(OrderRepositoryPort):
    """In-memory adapter for the OrderRepositoryPort."""

    def __init__(self) -> None:
        """Initialise the internal storage dictionary."""
        self._storage = {}

    def save(self, order, total: float) -> None:
        """Store the order and its total."""
        self._storage[order.order_id] = {
            "order": order,
            "total": total,
        }

    def get(self, order_id: str):
        """Return the stored record for an order id, or None."""
        return self._storage.get(order_id)


class InMemoryInventory(InventoryPort):
    """In-memory adapter for the InventoryPort."""

    def __init__(self, stock=None) -> None:
        """Initialise stock levels from an optional mapping of sku -> qty."""
        self._stock = dict(stock or {})

    def is_available(self, sku: str, quantity: int) -> bool:
        """Check whether the requested quantity is available."""
        return self._stock.get(sku, 0) >= quantity

    def reserve(self, sku: str, quantity: int) -> None:
        """Decrease the stock level for the sku."""
        self._stock[sku] = self._stock.get(sku, 0) - quantity


class StaticPricing(PricingPort):
    """Adapter that serves prices from a fixed lookup table."""

    def __init__(self, prices=None) -> None:
        """Initialise the price table."""
        self._prices = dict(prices or {})

    def unit_price(self, sku: str) -> float:
        """Return the configured price, defaulting to 0.0."""
        return float(self._prices.get(sku, 0.0))
"""In-memory adapter implementations of core-defined interfaces.

This module belongs to the `adapters` layer. It is stateful and depends
only on core-defined interfaces; it does not import the ports layer.
"""

from core_entity import InventoryPort, Order, OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """In-memory implementation of the order repository port.

    properties: stateful
    """

    def __init__(self) -> None:
        """Initialise an empty order store."""
        self._store: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist the order in the in-memory dictionary."""
        self._store[order.order_id] = order

    def get(self, order_id: str) -> Order:
        """Load an order by id."""
        return self._store[order_id]


class InMemoryInventory(InventoryPort):
    """In-memory implementation of the inventory port.

    properties: stateful
    """

    def __init__(self, initial_stock: dict[str, int] | None = None) -> None:
        """Initialise stock levels from an optional mapping."""
        self._stock: dict[str, int] = dict(initial_stock or {})

    def available(self, sku: str) -> int:
        """Return currently available stock for a sku."""
        return self._stock.get(sku, 0)

    def reserve(self, sku: str, quantity: int) -> None:
        """Decrement stock for a sku."""
        self._stock[sku] = self._stock.get(sku, 0) - quantity
"""Ports-layer data transfer objects.

This module belongs to the `ports` layer. It must not import core and
must not import adapters.
"""
import core_entity
import adapters_memory


class PlaceOrderRequest:
    """Incoming request to place an order."""

    def __init__(self, order_id: str, sku: str, quantity: int) -> None:
        """Capture the request fields."""
        self.order_id = order_id
        self.sku = sku
        self.quantity = quantity
        self._seed_inmemoryinventory = adapters_memory.InMemoryInventory()

    def _seed_use_inventoryport(self, dep: core_entity.InventoryPort):
        return dep

    def _seed_get_inmemoryinventory(self):
        return self._seed_inmemoryinventory


class PlaceOrderResponse:
    """Outgoing response for an order placement."""

    def __init__(self, order_id: str, status: str, message: str) -> None:
        """Capture the response fields."""
        self.order_id = order_id
        self.status = status
        self.message = message
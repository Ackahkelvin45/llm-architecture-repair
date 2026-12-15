"""
Composition root wiring the core service to its adapters.
"""

from core_service import OrderService
from adapters_persistence import InMemoryOrderRepository
from adapters_inventory import WarehouseInventory


def build_order_service() -> OrderService:
    """Build a fully wired OrderService instance."""
    repository = InMemoryOrderRepository()
    inventory = WarehouseInventory({"widget": 10, "gadget": 2})
    return OrderService(repository, inventory)
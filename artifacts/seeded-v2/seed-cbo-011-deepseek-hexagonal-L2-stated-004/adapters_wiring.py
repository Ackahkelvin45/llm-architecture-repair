"""Composition root wiring adapters into the core service.

This module belongs to the `adapters` layer and only exposes factory
functions.
"""

from adapters_api import OrderApi
from adapters_memory import InMemoryInventory, InMemoryOrderRepository
from core_service import OrderService


def build_order_api(initial_stock: dict[str, int] | None = None) -> OrderApi:
    """Build an OrderApi wired to in-memory adapters."""
    repository = InMemoryOrderRepository()
    inventory = InMemoryInventory(initial_stock=initial_stock)
    service = OrderService(orders=repository, inventory=inventory)
    return OrderApi(service)
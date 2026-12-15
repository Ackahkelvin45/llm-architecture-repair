"""Composition root.

This module wires ports and adapters together. It holds only factory
functions and no domain behaviour of its own.
"""

from core_service import OrderService
from adapters_http import OrderHttpController
from adapters_repositories import (
    InMemoryInventory,
    InMemoryOrderRepository,
    StaticPricing,
)


def build_order_service(repository=None, inventory=None, pricing=None):
    """Construct an OrderService with its outbound adapters."""
    repository = repository or InMemoryOrderRepository()
    inventory = inventory or InMemoryInventory({"SKU-1": 10, "SKU-2": 5})
    pricing = pricing or StaticPricing({"SKU-1": 9.99, "SKU-2": 24.5})
    return OrderService(repository, inventory, pricing)


def build_order_controller(service=None):
    """Construct the inbound HTTP adapter around the order service."""
    return OrderHttpController(service or build_order_service())


if __name__ == "__main__":
    controller = build_order_controller()
    print(controller.place("ORD-1", "SKU-1", 2))
    print(controller.place("ORD-2", "SKU-2", 99))
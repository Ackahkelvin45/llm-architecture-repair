"""Composition root wiring adapters and the domain together.

Holds only factory functions: it constructs the driven adapters, builds
the domain service, and hands the service to the driving adapter.
"""

from adapters_inventory import InMemoryInventoryAdapter
from adapters_repository import InMemoryOrderRepository
from core_order import OrderService


def build_order_service(inventory_adapter=None, repository_adapter=None) -> OrderService:
    """Construct a fully wired :class:`OrderService` instance."""
    inventory = inventory_adapter or InMemoryInventoryAdapter(
        stock={"SKU-1": 10, "SKU-2": 5}
    )
    repository = repository_adapter or InMemoryOrderRepository()
    return OrderService(inventory, repository)


def build_api(order_service=None):
    """Construct the driving adapter around the given (or new) service."""
    from adapters_api import OrderApiAdapter

    service = order_service or build_order_service()
    return OrderApiAdapter(service)


if __name__ == "__main__":  # pragma: no cover - manual smoke test
    api = build_api()
    response = api.place_order(
        order_id="ORD-001",
        customer_id="CUST-42",
        items=[{"sku": "SKU-1", "quantity": 2}, {"sku": "SKU-2", "quantity": 1}],
    )
    print(response)
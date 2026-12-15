"""Composition root wiring the hexagon together.

Only factory functions live here: they choose concrete adapters and inject
them into the core service so the application can be started.
"""

from core_service import OrderPlacementService
from adapters_store import ConsoleOrderNotifierAdapter, InMemoryOrderRepositoryAdapter
from adapters_api import OrderApiAdapter


def build_api() -> OrderApiAdapter:
    """Construct the fully wired order placement API adapter."""
    repository = InMemoryOrderRepositoryAdapter()
    notifier = ConsoleOrderNotifierAdapter()
    service = OrderPlacementService(repository=repository, notifier=notifier)
    return OrderApiAdapter(service=service)


if __name__ == "__main__":
    api = build_api()
    print(api.post_orders({"reference": "ORD-1", "items": [{"sku": "A", "quantity": 2}]}))
    print(api.post_orders({"reference": "ORD-2", "items": []}))
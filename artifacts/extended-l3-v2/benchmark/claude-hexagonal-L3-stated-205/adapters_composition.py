"""Composition root: wires adapters, ports and core services together.

Holds only factory functions (no classes), as permitted for composition
roots. This module may import from core, ports and adapters freely since
none of the layering restrictions apply to the composition root itself.
"""

from core_service import OrderService
from adapters_repository import InMemoryOrderRepository
from adapters_notifier import ConsoleNotifier
from adapters_api import OrderApiController


def build_order_service() -> OrderService:
    """Create a fully wired OrderService with in-memory persistence."""
    repository = InMemoryOrderRepository()
    notifier = ConsoleNotifier()
    return OrderService(repository, notifier)


def build_api_controller() -> OrderApiController:
    """Create an OrderApiController wired against a fresh OrderService."""
    service = build_order_service()
    return OrderApiController(service)


def run_demo() -> None:
    """Small runnable demonstration of the wired hexagonal system."""
    controller = build_api_controller()
    response = controller.handle_place_order_request({
        "customer_id": "cust-1",
        "items": [
            {"product_id": "sku-1", "quantity": 2, "unit_price": 9.99, "currency": "USD"},
            {"product_id": "sku-2", "quantity": 1, "unit_price": 19.99, "currency": "USD"},
        ],
    })
    print(response)


if __name__ == "__main__":
    run_demo()
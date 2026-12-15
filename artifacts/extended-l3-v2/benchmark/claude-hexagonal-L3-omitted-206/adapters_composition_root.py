"""Composition root: wires ports to concrete adapters and builds the app.

Contains only factory functions, as permitted for a wiring module, tying
together the core service with its adapters at the outermost layer.
"""

from core_domain import Product
from core_service import OrderService
from adapters_memory_repository import (
    InMemoryOrderRepository,
    InMemoryProductRepository,
)
from adapters_payment_gateway import FakePaymentGatewayAdapter
from adapters_notification import ConsoleNotificationAdapter
from adapters_api import OrderApiController


def build_product_catalog() -> InMemoryProductRepository:
    """Create and seed an in-memory product repository."""
    repo = InMemoryProductRepository()
    repo.add_product(Product("p1", "Widget", 9.99, 100))
    repo.add_product(Product("p2", "Gadget", 19.99, 50))
    return repo


def build_order_service() -> OrderService:
    """Assemble an OrderService with all its concrete adapters injected."""
    order_repository = InMemoryOrderRepository()
    product_repository = build_product_catalog()
    payment_gateway = FakePaymentGatewayAdapter(max_allowed_amount=5000.0)
    notification_service = ConsoleNotificationAdapter()
    return OrderService(
        order_repository, product_repository, payment_gateway,
        notification_service,
    )


def build_api_controller() -> OrderApiController:
    """Assemble the driving adapter (API controller) on top of the service."""
    service = build_order_service()
    return OrderApiController(service)


if __name__ == "__main__":
    controller = build_api_controller()

    place_response = controller.handle_place_order(
        {
            "customer_id": "cust-1",
            "items": [("p1", 2), ("p2", 1)],
        }
    )
    print("Place order response:", place_response)

    if place_response["status"] == 201:
        order_id = place_response["order_id"]
        print("Get order response:", controller.handle_get_order(order_id))
        print(
            "Cancel order response:",
            controller.handle_cancel_order(order_id),
        )
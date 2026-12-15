"""Composition root: wires concrete infrastructure implementations into
the application layer and exposes a ready-to-use presentation controller.

This module intentionally contains only factory functions (plus a demo
entry point), per the Clean Architecture principle that wiring should be
isolated from behaviour-carrying classes.
"""

from infrastructure_repository import InMemoryOrderRepository
from infrastructure_payment import SimplePaymentGateway
from infrastructure_notification import ConsoleNotificationService

from application_service import OrderService

from presentation_api import OrderController


def build_order_service() -> OrderService:
    """Create an OrderService wired with in-memory/demo infrastructure."""
    repository = InMemoryOrderRepository()
    payment_gateway = SimplePaymentGateway()
    notification_service = ConsoleNotificationService()
    return OrderService(repository, payment_gateway, notification_service)


def build_order_controller() -> OrderController:
    """Create a fully wired OrderController ready to handle requests."""
    service = build_order_service()
    return OrderController(service)


def main() -> None:
    """Demonstrate the order placement feature end to end."""
    controller = build_order_controller()

    place_result = controller.place_order(
        {
            "customer_id": "CUST-1",
            "currency": "USD",
            "items": [
                {"product_id": "SKU-1", "name": "Widget", "unit_price": "9.99", "quantity": 2},
                {"product_id": "SKU-2", "name": "Gadget", "unit_price": "19.99", "quantity": 1},
            ],
        }
    )
    print("Place order result:", place_result)

    if place_result["ok"]:
        order_id = place_result["data"]["order_id"]
        print("Get order result:", controller.get_order(order_id))
        print("Cancel order result:", controller.cancel_order(order_id))


if __name__ == "__main__":
    main()
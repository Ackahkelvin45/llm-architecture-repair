"""Composition root: wires together all layers for the application.

Contains only factory functions (no business behaviour) that
construct concrete infrastructure adapters and inject them into the
application service, then expose a presentation-layer controller.
A small demo run is included under __main__.
"""

from infrastructure_repository import (
    InMemoryOrderRepository,
    InMemoryCustomerRepository,
)
from infrastructure_payment import SimplePaymentGateway
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


def build_order_repository():
    """Factory for the Order repository adapter."""
    return InMemoryOrderRepository()


def build_customer_repository():
    """Factory for the Customer repository adapter."""
    return InMemoryCustomerRepository()


def build_payment_gateway():
    """Factory for the payment gateway adapter."""
    return SimplePaymentGateway()


def build_notification_service():
    """Factory for the notification adapter."""
    return ConsoleNotificationService()


def build_order_service() -> OrderService:
    """Factory assembling the OrderService use case with its dependencies."""
    return OrderService(
        order_repository=build_order_repository(),
        customer_repository=build_customer_repository(),
        payment_gateway=build_payment_gateway(),
        notification_service=build_notification_service(),
    )


def build_order_controller() -> OrderController:
    """Factory assembling the presentation-layer OrderController."""
    return OrderController(order_service=build_order_service())


if __name__ == "__main__":
    controller = build_order_controller()

    place_order_payload = {
        "customer_id": "CUST-1",
        "currency": "USD",
        "items": [
            {"product_id": "SKU-1", "name": "Keyboard", "unit_price": "49.99", "quantity": 2},
            {"product_id": "SKU-2", "name": "Mouse", "unit_price": "19.99", "quantity": 1},
        ],
    }

    result = controller.handle_place_order(place_order_payload)
    print("Place order result:", result)

    if result["status_code"] == 201:
        order_id = result["body"]["order_id"]
        status_result = controller.handle_get_order_status(order_id)
        print("Order status result:", status_result)

    # Demonstrate a failure path: unknown customer.
    bad_payload = {
        "customer_id": "CUST-999",
        "currency": "USD",
        "items": [{"product_id": "SKU-1", "name": "Keyboard", "unit_price": "10.00", "quantity": 1}],
    }
    print("Bad customer result:", controller.handle_place_order(bad_payload))
"""Composition root wiring all layers together and providing a runnable demo.

Only factory/wiring functions live here -- no business behaviour.
"""

from domain_entity import Product
from domain_value_objects import Money
from infrastructure_repository import InMemoryProductRepository, InMemoryOrderRepository
from infrastructure_payment import SimulatedPaymentGateway
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


def build_order_controller() -> OrderController:
    """Wire concrete infrastructure adapters into the application service
    and return a ready-to-use presentation-layer controller."""

    product_repository = InMemoryProductRepository()
    product_repository.seed(
        [
            Product("P1", "Wireless Mouse", Money(2500, "USD"), stock=10),
            Product("P2", "Mechanical Keyboard", Money(7500, "USD"), stock=5),
            Product("P3", "USB-C Cable", Money(50, "USD"), stock=100),
        ]
    )
    order_repository = InMemoryOrderRepository()
    payment_gateway = SimulatedPaymentGateway()
    notification_service = ConsoleNotificationService()

    order_service = OrderService(
        order_repository=order_repository,
        product_repository=product_repository,
        payment_gateway=payment_gateway,
        notification_service=notification_service,
    )
    return OrderController(order_service)


def main() -> None:
    """Demonstrates the wired system end to end."""
    controller = build_order_controller()

    place_result = controller.place_order(
        {
            "customer_id": "CUST-1",
            "street": "123 Main St",
            "city": "Springfield",
            "postal_code": "00000",
            "country": "US",
            "items": [
                {"product_id": "P1", "quantity": 2},
                {"product_id": "P3", "quantity": 3},
            ],
        }
    )
    print("Place order result:", place_result)

    if place_result["status"] == 201:
        order_id = place_result["body"]["order_id"]

        fetch_result = controller.get_order(order_id)
        print("Fetch order result:", fetch_result)

        cancel_result = controller.cancel_order(order_id)
        print("Cancel order result:", cancel_result)


if __name__ == "__main__":
    main()
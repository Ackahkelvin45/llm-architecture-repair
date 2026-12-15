"""Composition root: wires all layers together and demonstrates the flow.

This module is the only place that knows about concrete implementations
from every layer; it assembles them according to the Dependency Rule
(dependencies point inward) and exposes a ready-to-use controller.
"""
from domain_entity import Product
from domain_value_objects import Money
from infrastructure_repository import InMemoryProductRepository, InMemoryOrderRepository
from infrastructure_notification import ConsoleNotificationGateway
from application_service import OrderService
from presentation_api import OrderController


class CompositionRoot:
    """Builds and wires together all layers of the application."""

    def __init__(self):
        self.product_repository = InMemoryProductRepository()
        self.order_repository = InMemoryOrderRepository()
        self.notification_gateway = ConsoleNotificationGateway()
        self.order_service = OrderService(
            self.order_repository, self.product_repository, self.notification_gateway
        )
        self.controller = OrderController(self.order_service)

    def seed_catalog(self) -> None:
        """Populate the product catalog with initial demo data."""
        self.product_repository.save(Product("P1", "Widget", Money(1000), 10))
        self.product_repository.save(Product("P2", "Gadget", Money(2500), 5))


def build_application() -> CompositionRoot:
    """Factory function assembling a ready-to-use application instance."""
    root = CompositionRoot()
    root.seed_catalog()
    return root


def main() -> None:
    """Run a small end-to-end demonstration of the order placement flow."""
    app = build_application()

    place_result = app.controller.place_order(
        {
            "customer_id": "CUST-1",
            "items": [
                {"product_id": "P1", "quantity": 2},
                {"product_id": "P2", "quantity": 1},
            ],
        }
    )
    print("Place order result:", place_result)

    if place_result["status"] == "ok":
        order_id = place_result["data"]["order_id"]
        print("Get order result:", app.controller.get_order(order_id))
        print("Cancel order result:", app.controller.cancel_order(order_id))

    print("Invalid product result:", app.controller.place_order(
        {"customer_id": "CUST-2", "items": [{"product_id": "P99", "quantity": 1}]}
    ))


if __name__ == "__main__":
    main()
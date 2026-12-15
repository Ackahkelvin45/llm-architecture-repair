"""Composition root that wires domain, application and infrastructure components together."""

from domain_entity import Product
from domain_value_objects import Money
from application_service import ProductCatalogService, OrderService
from infrastructure_repository import (
    InMemoryOrderRepository,
    InMemoryProductRepository,
)
from infrastructure_gateway import ConsoleNotificationGateway, SequentialIdGenerator
from presentation_api import OrderController


def build_order_controller() -> OrderController:
    """Factory function assembling a fully wired OrderController instance."""
    product_repository = InMemoryProductRepository()
    product_repository.seed(
        [
            Product("P1", "Widget", Money(9.99, "USD"), 100),
            Product("P2", "Gadget", Money(19.99, "USD"), 50),
        ]
    )

    order_repository = InMemoryOrderRepository()
    catalog_service = ProductCatalogService(product_repository)
    id_generator = SequentialIdGenerator()
    notification_gateway = ConsoleNotificationGateway()

    order_service = OrderService(
        order_repository=order_repository,
        product_catalog_service=catalog_service,
        id_generator=id_generator,
        notification_gateway=notification_gateway,
    )

    return OrderController(order_service)


if __name__ == "__main__":
    controller = build_order_controller()

    place_result = controller.place_order(
        {
            "customer_id": "C1",
            "items": [
                {"product_id": "P1", "quantity": 2},
                {"product_id": "P2", "quantity": 1},
            ],
        }
    )
    print("Place order:", place_result)

    order_id = place_result["body"]["order_id"]

    fetch_result = controller.get_order(order_id)
    print("Fetch order:", fetch_result)

    cancel_result = controller.cancel_order(order_id)
    print("Cancel order:", cancel_result)

    missing_result = controller.get_order("ORD-99999")
    print("Missing order:", missing_result)
"""Composition root wiring together all layers for the order placement feature."""

from domain_entity import Customer, Product
from domain_value_objects import Money
from infrastructure_repository import (
    InMemoryOrderRepository,
    InMemoryCustomerRepository,
    InMemoryProductRepository,
)
from infrastructure_notification import ConsoleNotificationGateway
from application_service import OrderService
from presentation_api import OrderController


def build_order_controller() -> OrderController:
    """Factory function that wires up all layers and returns a ready-to-use OrderController."""
    order_repository = InMemoryOrderRepository()
    customer_repository = InMemoryCustomerRepository()
    product_repository = InMemoryProductRepository()
    notification_gateway = ConsoleNotificationGateway()

    _seed_sample_data(customer_repository, product_repository)

    order_service = OrderService(
        order_repository=order_repository,
        customer_repository=customer_repository,
        product_repository=product_repository,
        notification_gateway=notification_gateway,
    )
    return OrderController(order_service)


def _seed_sample_data(customer_repository, product_repository):
    """Populates the in-memory repositories with sample customers and products."""
    customer_repository.add(
        Customer(customer_id="CUST-1", name="Alice", email="alice@example.com")
    )
    product_repository.add(
        Product(product_id="PROD-1", name="Widget", unit_price=Money(9.99), stock=100)
    )
    product_repository.add(
        Product(product_id="PROD-2", name="Gadget", unit_price=Money(19.99), stock=50)
    )


if __name__ == "__main__":
    controller = build_order_controller()

    result = controller.place_order(
        {
            "customer_id": "CUST-1",
            "items": [
                {"product_id": "PROD-1", "quantity": 2},
                {"product_id": "PROD-2", "quantity": 1},
            ],
            "currency": "USD",
        }
    )
    print(result)

    if result["status"] == "success":
        order_id = result["data"]["order_id"]
        print(controller.get_order(order_id))
        print(controller.cancel_order(order_id))
        print(controller.get_order(order_id))
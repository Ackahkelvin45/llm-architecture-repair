"""Composition root: wires together concrete implementations from all
layers and exposes ready-to-use presentation components. Contains only
factory functions, as permitted by the architectural constraints.
"""

from domain_entities import Product, Customer
from domain_value_objects import Money
from application_service import OrderService
from infrastructure_repository import (
    InMemoryProductRepository,
    InMemoryCustomerRepository,
    InMemoryOrderRepository,
)
from infrastructure_notification import ConsoleNotificationGateway
from infrastructure_idgen import SequentialIdGenerator
from presentation_api import OrderApiController


def build_order_service(product_repo, customer_repo, order_repo) -> OrderService:
    """Assembles an OrderService with concrete infrastructure adapters."""
    id_generator = SequentialIdGenerator(prefix="ORD")
    notification_gateway = ConsoleNotificationGateway()
    return OrderService(
        product_repository=product_repo,
        customer_repository=customer_repo,
        order_repository=order_repo,
        id_generator=id_generator,
        notification_gateway=notification_gateway,
    )


def build_seeded_repositories():
    """Creates in-memory repositories pre-populated with demo data."""
    product_repo = InMemoryProductRepository()
    customer_repo = InMemoryCustomerRepository()
    order_repo = InMemoryOrderRepository()

    product_repo.seed(Product("P1", "Wireless Mouse", Money(2500, "USD"), stock_quantity=10))
    product_repo.seed(Product("P2", "Mechanical Keyboard", Money(7500, "USD"), stock_quantity=5))
    customer_repo.seed(Customer("C1", "Ada Lovelace", "ada@example.com"))

    return product_repo, customer_repo, order_repo


def build_order_api_controller() -> OrderApiController:
    """Builds a fully wired OrderApiController ready to handle requests."""
    product_repo, customer_repo, order_repo = build_seeded_repositories()
    order_service = build_order_service(product_repo, customer_repo, order_repo)
    return OrderApiController(order_service)


if __name__ == "__main__":
    controller = build_order_api_controller()

    request_payload = {
        "customer_id": "C1",
        "items": [
            {"product_id": "P1", "quantity": 2},
            {"product_id": "P2", "quantity": 1},
        ],
    }

    result = controller.handle_place_order(request_payload)
    print(result)
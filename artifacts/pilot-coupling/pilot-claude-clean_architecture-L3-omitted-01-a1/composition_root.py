"""Composition root: wires domain, application, and infrastructure implementations together."""

from application_service import OrderService
from infrastructure_repository import InMemoryOrderRepository, InMemoryStockRepository
from infrastructure_notification import ConsoleNotificationGateway
from infrastructure_id_generator import SequentialIdGenerator
from presentation_api import OrderController
from domain_value_objects import Money


def build_price_catalog() -> dict:
    """Create a simple in-memory product price catalog."""
    return {
        "SKU-1": Money(19.99, "USD"),
        "SKU-2": Money(49.50, "USD"),
        "SKU-3": Money(5.00, "USD"),
    }


def build_initial_stock() -> dict:
    """Create initial stock levels for the demo product catalog."""
    return {"SKU-1": 100, "SKU-2": 50, "SKU-3": 200}


def create_order_controller() -> OrderController:
    """Factory that assembles all layers and returns a ready-to-use OrderController."""
    order_repository = InMemoryOrderRepository()
    stock_repository = InMemoryStockRepository(build_initial_stock())
    id_generator = SequentialIdGenerator(prefix="ORD")
    notification_gateway = ConsoleNotificationGateway()
    price_catalog = build_price_catalog()

    order_service = OrderService(
        order_repository=order_repository,
        stock_repository=stock_repository,
        id_generator=id_generator,
        notification_gateway=notification_gateway,
        price_lookup=price_catalog,
    )

    return OrderController(order_service)


if __name__ == "__main__":
    controller = create_order_controller()

    place_payload = {
        "customer_id": "CUST-1",
        "items": [
            {"product_id": "SKU-1", "quantity": 2},
            {"product_id": "SKU-3", "quantity": 5},
        ],
        "street": "123 Main St",
        "city": "Metropolis",
        "postal_code": "12345",
        "country": "USA",
    }

    result = controller.handle_place_order(place_payload)
    print(result)

    if result["status_code"] == 201:
        order_id = result["body"]["order_id"]
        fetch_result = controller.handle_get_order(order_id)
        print(fetch_result)
"""Composition root wiring the model, controller and view together."""

from model_inventory import Inventory
from model_order_repository_memory import InMemoryOrderRepository
from controller_order_service import OrderService
from view_order_api import OrderApiView


def build_order_api() -> OrderApiView:
    """Construct a fully wired OrderApiView with in-memory dependencies."""
    inventory = Inventory()
    inventory.set_stock("widget", 100)
    inventory.set_stock("gadget", 50)

    repository = InMemoryOrderRepository()
    service = OrderService(repository=repository, inventory=inventory)
    return OrderApiView(service=service)


if __name__ == "__main__":
    api = build_order_api()

    created = api.handle_place_order(
        {
            "order_id": "ord-1",
            "customer_id": "cust-1",
            "items": [
                {"product_id": "widget", "quantity": 2, "unit_price": "9.99"},
                {"product_id": "gadget", "quantity": 1, "unit_price": "19.50"},
            ],
        }
    )
    print(created)

    fetched = api.handle_get_order({"order_id": "ord-1"})
    print(fetched)

    rejected = api.handle_place_order(
        {
            "order_id": "ord-2",
            "customer_id": "cust-2",
            "items": [{"product_id": "widget", "quantity": 9999, "unit_price": "1.00"}],
        }
    )
    print(rejected)
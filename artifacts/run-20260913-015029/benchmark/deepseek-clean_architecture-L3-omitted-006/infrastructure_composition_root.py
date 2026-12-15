"""Composition root: wires concrete infrastructure into the application."""

from application_service import OrderApplicationService
from infrastructure_store import InMemoryInventoryGateway, InMemoryOrderRepository
from presentation_api import OrderAPI


def build_api(stock: dict | None = None) -> OrderAPI:
    """Build an OrderAPI wired with in-memory infrastructure adapters."""
    repository = InMemoryOrderRepository()
    inventory = InMemoryInventoryGateway(stock or {"SKU-1": 10, "SKU-2": 5})
    service = OrderApplicationService(repository, inventory)
    return OrderAPI(service)


if __name__ == "__main__":
    api = build_api()
    response = api.place_order(
        {"customer_id": "CUST-1", "sku": "SKU-1", "quantity": 2}
    )
    print(response)

    if response["status"] == 201:
        order_id = response["body"]["order_id"]
        print(api.get_order(order_id))

    print(api.place_order({"customer_id": "CUST-2", "sku": "SKU-2", "quantity": 99}))
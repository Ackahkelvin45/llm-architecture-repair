"""Composition root: wires dependencies and exposes a runnable demo."""
from domain_entity import OrderRequest
from application_service import OrderService
from infrastructure_store import InMemoryOrderRepository
from presentation_api import OrderApi


def build_api() -> OrderApi:
    """Construct the fully wired API with an in-memory backing store."""
    repository = InMemoryOrderRepository()
    inventory = {"WIDGET-01": 10, "GADGET-02": 3}
    service = OrderService(repository, inventory)
    return OrderApi(service)


def main() -> None:
    """Run a few representative requests through the wired system."""
    api = build_api()

    requests = [
        {"customer_id": "C-1", "sku": "WIDGET-01",
         "quantity": 2, "unit_price": 19.99},
        {"customer_id": "C-2", "sku": "GADGET-02",
         "quantity": 5, "unit_price": 4.50},
        {"customer_id": "C-3", "sku": "WIDGET-01",
         "quantity": 0, "unit_price": 19.99},
    ]

    for raw in requests:
        print(api.place_order(raw))


if __name__ == "__main__":
    main()
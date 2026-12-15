"""Composition root wiring adapters, service and controller together."""

from core_models import Product
from core_service import OrderService
from adapters_memory import InMemoryProductCatalog, InMemoryOrderRepository
from adapters_http import OrderHttpController


def build_application() -> dict:
    """Wire the hexagon and return the assembled components."""
    catalog = InMemoryProductCatalog([
        Product("P1", "Keyboard", 49.99),
        Product("P2", "Mouse", 19.50),
        Product("P3", "Monitor", 199.00),
    ])
    repository = InMemoryOrderRepository()
    service = OrderService(catalog=catalog, repository=repository)
    controller = OrderHttpController(service=service)
    return {
        "catalog": catalog,
        "repository": repository,
        "service": service,
        "controller": controller,
    }


if __name__ == "__main__":
    app = build_application()
    controller = app["controller"]
    response = controller.handle_place_order({
        "customer_id": "CUST-42",
        "items": [
            {"product_id": "P1", "quantity": 2},
            {"product_id": "P2", "quantity": 1},
        ],
    })
    print("Place order response:", response)
    print("Orders:", controller.handle_list_orders(app["repository"]))
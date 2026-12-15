"""Composition root wiring the MVC components together."""

from controller_order import OrderController
from model_repository import OrderRepository
from model_service import OrderService
from view_order import OrderView


def build_application() -> OrderController:
    """Construct and wire a fully-initialised order controller."""
    repository = OrderRepository()
    service = OrderService(repository)
    view = OrderView()
    return OrderController(service, view)


if __name__ == "__main__":
    controller = build_application()

    status, payload = controller.create_order({"customer_id": "C-100"})
    print(status, payload)
    order_id = payload["order"]["order_id"]

    status, payload = controller.add_item({
        "order_id": order_id,
        "sku": "SKU-1",
        "name": "Widget",
        "unit_price_cents": 1999,
        "quantity": 3,
    })
    print(status, payload)

    status, payload = controller.place_order({"order_id": order_id})
    print(status, payload)

    status, payload = controller.list_orders({})
    print(status, payload)
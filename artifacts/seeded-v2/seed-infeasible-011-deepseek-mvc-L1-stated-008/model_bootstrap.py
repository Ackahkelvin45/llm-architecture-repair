"""Composition root that wires the layers together."""

from controller_order import OrderService
from controller_api import OrderController
from view_http import OrderView


def build_controller():
    """Construct an OrderController with its service and view dependencies."""
    service = OrderService()
    view = OrderView()
    return OrderController(service=service, view=view)


if __name__ == "__main__":
    controller = build_controller()
    payload = '{"customer_email": "ana@example.com", "items": [{"sku": "A1", "quantity": 2, "unit_price": 9.99}]}'
    print(controller.handle_place_order(payload))
    print(controller.handle_list_orders())
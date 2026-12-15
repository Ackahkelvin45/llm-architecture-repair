"""Composition root wiring model, service, controller and view together."""

from __future__ import annotations

from controller_order import OrderController
from model_order import OrderRepository
from model_service import OrderService
from view_order import OrderConsoleView, OrderView


def build_controller() -> OrderController:
    """Construct the controller with its service and repository wired in."""
    repository = OrderRepository()
    service = OrderService(repository)
    return OrderController(service)


def build_view() -> OrderConsoleView:
    """Construct the console view."""
    return OrderConsoleView(OrderView())


def main() -> None:
    """Entry point exercising the full MVC flow."""
    controller = build_controller()
    view = build_view()

    place_response = controller.place_order(
        {
            "customer_id": "cust-42",
            "items": [
                {"sku": "WIDGET-1", "unit_price": "19.99", "quantity": 2},
                {"sku": "GADGET-7", "unit_price": "5.50", "quantity": 3},
            ],
        }
    )
    view.show(place_response)

    order_id = place_response[1].get("order_id")
    if isinstance(order_id, int):
        view.show(controller.get_order(order_id))

    view.show(controller.get_order(9999))


if __name__ == "__main__":
    main()
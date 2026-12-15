"""Composition root wiring model, controller, and view together."""

from model_repository import OrderRepository
from model_service import OrderService
from controller_order import OrderController
from view_order import OrderView


def build_order_system() -> tuple:
    """Build and return a wired (controller, view) pair."""
    repository = OrderRepository()
    service = OrderService(repository)
    controller = OrderController(service)
    view = OrderView()
    return controller, view


def main() -> None:
    """Run a small end-to-end demonstration of the order flow."""
    controller, view = build_order_system()

    placed = controller.place_order(
        {
            "customer": "Ada Lovelace",
            "lines": [
                {"sku": "WIDGET", "quantity": 2, "unit_price": 25.0},
                {"sku": "GIZMO", "quantity": 3, "unit_price": 40.0},
            ],
        }
    )
    print(view.render(placed))

    order_id = placed["data"]["order_id"]
    print()
    print(view.render_summary(controller.quote_order(order_id)))

    print()
    print(view.render(controller.get_order("ORD-9999")))


if __name__ == "__main__":
    main()
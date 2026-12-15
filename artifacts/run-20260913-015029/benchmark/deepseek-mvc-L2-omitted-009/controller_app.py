"""Composition root wiring the layers for the order feature."""

from model_repository import OrderRepository
from controller_order import OrderController
from model_service import OrderService
from view_order import OrderView


def build_app() -> OrderView:
    """Construct the object graph and return the top-level view."""
    repository = OrderRepository()
    controller = OrderController(repository)
    service = OrderService(controller)
    return OrderView(service)


def main() -> None:
    """Run a small demonstration of the wired application."""
    view = build_app()
    print(view.place_order("ORD-1", "CUST-1", [
        {"product_id": "P-100", "quantity": 2, "unit_price": 9.5},
        {"product_id": "P-200", "quantity": 1, "unit_price": 20.0},
    ]))
    print(view.show_order("ORD-1"))
    print(view.show_all())


if __name__ == "__main__":
    main()
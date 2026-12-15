"""Composition root wiring the model, controller, service and view layers."""

from controller_order import OrderController
from controller_order_service import OrderService
from model_repository import InMemoryOrderRepository
from view_order_console import OrderConsoleView


def build_application() -> tuple[OrderService, OrderConsoleView]:
    """Construct the wired application and return the service and view."""
    repository = InMemoryOrderRepository()
    controller = OrderController(repository)
    service = OrderService(controller)
    view = OrderConsoleView()
    return service, view


def main() -> None:
    """Run a small demo of the wired backend feature."""
    service, view = build_application()
    summary = service.place_order(
        customer_id="cust-1",
        items=[
            {"product_id": "p-100", "quantity": 2, "unit_price": 9.99},
            {"product_id": "p-200", "quantity": 1, "unit_price": 24.50},
        ],
    )
    print(view.render_summary(summary))


if __name__ == "__main__":
    main()
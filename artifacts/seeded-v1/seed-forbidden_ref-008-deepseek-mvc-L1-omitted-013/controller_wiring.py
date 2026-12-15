"""Composition root: builds the object graph for the order feature."""

from controller_order import OrderController
from model_repository import InMemoryOrderRepository
from model_service import OrderService
from view_order import OrderConsoleView


def build_view(repository=None) -> OrderConsoleView:
    """Construct a wired OrderConsoleView with its full dependency chain."""
    repo = repository if repository is not None else InMemoryOrderRepository()
    service = OrderService(repo)
    controller = OrderController(service)
    return OrderConsoleView(controller)


if __name__ == "__main__":
    view = build_view()
    print(view.place_order(
        order_id="ORD-1",
        customer_id="CUST-42",
        items=[
            {"sku": "WIDGET", "unit_price_cents": 2500, "quantity": 2},
            {"sku": "GADGET", "unit_price_cents": 1000, "quantity": 1},
        ],
    ))
    print(view.show_order("ORD-1"))
    print(view.show_order("MISSING"))
"""Composition root wiring model, controller, and view together."""

from controller_order import OrderController
from model_order import Customer
from model_repository import InMemoryOrderRepository
from model_service import OrderPlacementService
from view_cli import OrderConsoleView


def build_view() -> OrderConsoleView:
    """Assemble the full object graph and return the ready-to-use view."""
    customers = [Customer(customer_id="C-1", name="Ada Lovelace")]
    repository = InMemoryOrderRepository(customers)
    service = OrderPlacementService(repository)
    controller = OrderController(service)
    return OrderConsoleView(controller)


if __name__ == "__main__":
    build_view().run_demo("C-1")
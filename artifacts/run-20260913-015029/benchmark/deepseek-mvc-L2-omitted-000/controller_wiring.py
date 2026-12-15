"""Composition root wiring the MVC components together.

Contains factory functions only; no business logic lives here. Import
this module to obtain a ready-to-use controller.
"""

from controller_order import OrderController
from model_repository import InMemoryOrderRepository
from model_service import OrderService
from view_order import OrderView


def build_controller() -> OrderController:
    """Assemble repository, service, view and controller into a unit."""
    repository = InMemoryOrderRepository()
    service = OrderService(repository)
    view = OrderView()
    return OrderController(service, view)
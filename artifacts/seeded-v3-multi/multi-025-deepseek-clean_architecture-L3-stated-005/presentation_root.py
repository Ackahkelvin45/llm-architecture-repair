"""
Composition root: wires infrastructure adapters into application services
and exposes them to the presentation layer.

This module holds only factory functions; it is the single place where
inner layers are connected to outer ones.
"""

from application_service import OrderService
from infrastructure_store import InMemoryOrderRepository, LoggingEventPublisher
from presentation_api import OrderController


def build_controller() -> OrderController:
    """Construct the full dependency graph and return a controller."""
    repository = InMemoryOrderRepository()
    publisher = LoggingEventPublisher()
    service = OrderService(repository, publisher)
    return OrderController(service)


if __name__ == "__main__":
    controller = build_controller()
    print(controller.handle_create({"order_id": "o1", "customer_id": "c1"}))
    print(controller.handle_add_line("o1", {"product_id": "p1", "quantity": 2, "unit_price_cents": 500}))
    print(controller.handle_place("o1"))
    print(controller.handle_list())
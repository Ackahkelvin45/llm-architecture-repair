"""Composition root: wires layers together and runs a demo scenario.

This module holds only factory functions and a small ``main`` entry point. It
is the only place where concrete infrastructure is bound to application
ports, keeping the direction of dependencies inward-facing.
"""

from __future__ import annotations

from application_service import OrderService
from domain_factory import OrderFactory
from infrastructure_eventbus import InMemoryEventBus
from infrastructure_logger import EventLogWriter
from infrastructure_store import InMemoryCustomerRepository, InMemoryOrderRepository
from presentation_api import OrderController
from presentation_request import OrderRequestParser
from presentation_response import OrderResponseFormatter


def build_order_controller() -> OrderController:
    """Construct a fully wired ``OrderController`` and its dependencies.

    Returns:
        A controller ready to receive order requests.
    """
    customer_repository = InMemoryCustomerRepository(
        customers=[{"id": "cust-1", "name": "Ada Lovelace"}]
    )
    order_repository = InMemoryOrderRepository()
    event_bus = InMemoryEventBus()
    event_bus.subscribe("OrderConfirmed", EventLogWriter())

    order_service = OrderService(
        customer_repository=customer_repository,
        order_repository=order_repository,
        event_publisher=event_bus,
        order_factory=OrderFactory(),
    )
    return OrderController(order_service)


def main() -> None:
    """Run a small demonstration of the order placement use case."""
    controller = build_order_controller()
    parser = OrderRequestParser()
    formatter = OrderResponseFormatter()

    raw_request = {
        "customer_id": "cust-1",
        "items": [
            {"sku": "widget", "quantity": 3, "unit_price": 9.99},
            {"sku": "gadget", "quantity": 1, "unit_price": 24.5},
        ],
    }

    try:
        parsed = parser.parse(raw_request)
    except ValueError as exc:
        print(formatter.failure(str(exc)))
        return

    response = controller.post_order(parsed)
    print(response)


if __name__ == "__main__":
    main()
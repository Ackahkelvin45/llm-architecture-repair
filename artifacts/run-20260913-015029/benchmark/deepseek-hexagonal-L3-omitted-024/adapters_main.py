"""Composition root: wires adapters to the core service."""

from __future__ import annotations

from adapters_http import OrderController
from adapters_repository import FakePaymentGateway, InMemoryOrderRepository
from core_service import OrderService


def build_order_controller() -> OrderController:
    """Construct a fully wired order controller."""
    repository = InMemoryOrderRepository()
    payment_gateway = FakePaymentGateway()
    service = OrderService(repository, payment_gateway)
    return OrderController(service)


def main() -> None:
    """Run a small demonstration of the placed-order flow."""
    controller = build_order_controller()
    response = controller.handle_place_order(
        {
            "order_id": "ord-1",
            "customer_id": "cust-42",
            "items": [("sku-a", 2, 9.5), ("sku-b", 1, 20.0)],
        }
    )
    print(response)


if __name__ == "__main__":
    main()
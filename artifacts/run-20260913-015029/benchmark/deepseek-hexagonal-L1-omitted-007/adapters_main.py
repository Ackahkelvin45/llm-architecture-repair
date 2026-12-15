"""Composition root wiring the hexagon together.

This module is intentionally thin: it only builds adapters, injects them into
the application service, and runs a small demonstration.
"""

from adapters_api import OrderApi
from adapters_storage import FakePaymentGateway, InMemoryOrderRepository
from core_service import OrderService


def build_order_api() -> OrderApi:
    """Construct a fully wired OrderApi with in-memory adapters."""
    repository = InMemoryOrderRepository()
    gateway = FakePaymentGateway()
    service = OrderService(repository, gateway)
    return OrderApi(service)


def main() -> None:
    """Run a tiny end-to-end example through the hexagon."""
    api = build_order_api()
    created = api.post_orders(
        {
            "order_id": "ORD-1",
            "customer_id": "CUST-42",
            "items": [
                {"sku": "WIDGET", "quantity": 2, "unit_price": 9.5},
                {"sku": "GADGET", "quantity": 1, "unit_price": 25.0},
            ],
        }
    )
    print("placed:", created)
    print("fetched:", api.get_orders("ORD-1"))


if __name__ == "__main__":
    main()
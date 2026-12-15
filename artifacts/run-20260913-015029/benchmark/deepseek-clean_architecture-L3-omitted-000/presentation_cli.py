"""Composition root: wires adapters to the service and runs a demo session."""

from __future__ import annotations

from application_service import OrderService
from infrastructure_store import (
    FakePaymentGateway,
    InMemoryOrderRepository,
    LoggingOrderNotifier,
)
from presentation_api import OrderApi


def build_api() -> OrderApi:
    """Construct the object graph and return a ready-to-use OrderApi."""
    repository = InMemoryOrderRepository()
    payment_gateway = FakePaymentGateway()
    notifier = LoggingOrderNotifier()
    service = OrderService(
        repository=repository,
        payment_gateway=payment_gateway,
        notifier=notifier,
        currency="EUR",
    )
    return OrderApi(service)


def main() -> None:
    """Run a small scripted demonstration of the wired system."""
    api = build_api()

    print(api.place_order(["ORD-1", "CUST-7", "SKU-A:1999:2", "SKU-B:450:1"]))
    print(api.show_order("ORD-1"))
    print(api.place_order(["ORD-2", "CUST-8"]))
    print(api.place_order(["ORD-3", "CUST-9", "SKU-C:bad:1"]))


if __name__ == "__main__":
    main()
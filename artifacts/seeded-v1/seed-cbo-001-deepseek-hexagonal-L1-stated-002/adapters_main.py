"""Composition root: wires ports to adapters and runs a demo scenario."""

from adapters_api import OrderApiAdapter
from adapters_payment import ConsoleNotifier, FakePaymentGateway
from adapters_persistence import InMemoryOrderRepository
from core_service import OrderService


def build_application() -> OrderApiAdapter:
    """Construct the object graph and return the inbound API adapter."""
    repository = InMemoryOrderRepository()
    payment = FakePaymentGateway()
    notifier = ConsoleNotifier()

    service = OrderService(
        repository=repository,
        payment=payment,
        notifier=notifier,
    )
    return OrderApiAdapter(service)


def main() -> None:
    """Run a small end-to-end demonstration of the wired application."""
    api = build_application()

    response = api.handle_place_order(
        {
            "customer_id": "cust-42",
            "lines": [
                {"product_id": "sku-1", "unit_price_cents": 1999, "quantity": 2},
                {"product_id": "sku-2", "unit_price_cents": 499, "quantity": 1},
            ],
        }
    )
    print("place_order ->", response)

    bad_response = api.handle_place_order({"customer_id": "cust-42", "lines": []})
    print("invalid ->", bad_response)


if __name__ == "__main__":
    main()
"""Composition root wiring adapters into the application core."""

from core_service import OrderPlacementService
from adapters_repository import InMemoryOrderRepository
from adapters_gateways import FakePaymentGateway, ConsoleNotifier
from adapters_entrypoint import OrderApi


def build_api(payment_succeeds: bool = True) -> OrderApi:
    """Construct an OrderApi with a full adapter stack wired in."""
    repository = InMemoryOrderRepository()
    gateway = FakePaymentGateway(always_succeed=payment_succeeds)
    notifier = ConsoleNotifier()
    service = OrderPlacementService(repository, gateway, notifier)
    return OrderApi(service)


if __name__ == "__main__":
    api = build_api()
    result = api.create_order(
        order_id="ORD-1",
        customer_id="CUST-42",
        items=[("SKU-1", 2, 1500), ("SKU-2", 1, 999)],
    )
    print(result)
    print(api.get_order("ORD-1"))
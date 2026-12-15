"""Composition root wiring core services with concrete adapters.

Holds only factory functions, as permitted for a wiring module.
"""

from adapters_repository import InMemoryOrderRepository
from adapters_payment import FakePaymentGatewayAdapter
from adapters_notification import ConsoleNotificationAdapter
from adapters_api import OrderApiAdapter
from core_service import OrderService
from ports_commands import PlaceOrderRequest


def build_order_api_adapter():
    """Assemble an OrderApiAdapter with in-memory, fake-payment dependencies."""
    repository = InMemoryOrderRepository()
    payment_gateway = FakePaymentGatewayAdapter()
    notifier = ConsoleNotificationAdapter()
    service = OrderService(repository, payment_gateway, notifier)
    return OrderApiAdapter(service)


def run_demo():
    """Run a small end-to-end demonstration of placing an order."""
    api = build_order_api_adapter()
    request = PlaceOrderRequest(
        order_id="ORD-1001",
        customer_id="CUST-42",
        items=[("SKU-1", 2, 15.0), ("SKU-2", 1, 30.0)],
    )
    return api.place_order(request)


if __name__ == "__main__":
    result = run_demo()
    print(result)
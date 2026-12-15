"""Composition root: the only place concrete adapters meet the core.

Holds factory functions that assemble a fully wired OrderApi.
"""

from adapters_api import OrderApi
from adapters_memory import AlwaysApprovePaymentGateway, InMemoryOrderRepository
from core_service import OrderService


def build_order_api() -> OrderApi:
    """Assemble the default in-memory stack and return a ready OrderApi."""
    repository = InMemoryOrderRepository()
    gateway = AlwaysApprovePaymentGateway()
    service = OrderService(order_repository=repository, payment_gateway=gateway)
    return OrderApi(service)


def build_order_api_with(repository, gateway) -> OrderApi:
    """Assemble an OrderApi using caller-supplied adapter implementations."""
    service = OrderService(order_repository=repository, payment_gateway=gateway)
    return OrderApi(service)


if __name__ == "__main__":
    api = build_order_api()
    response = api.create_order(
        {
            "order_id": "ord-1",
            "customer_id": "cust-42",
            "items": [("sku-9", 2, 1500), ("sku-3", 1, 250)],
        }
    )
    print(response)
    print(api.fetch_order("ord-1"))
"""Composition root wiring adapters, ports and core services together.
Contains only factory functions plus a small demo entry point, no business
behaviour of its own."""

from core_domain import Product, Customer
from core_order_service import OrderService
from adapters_memory_repository import (
    InMemoryProductRepository,
    InMemoryOrderRepository,
    InMemoryCustomerRepository,
)
from adapters_email_notifier import ConsoleEmailNotifier
from adapters_payment_gateway import SimplePaymentGatewayAdapter
from adapters_api import OrderApiAdapter


def build_order_api() -> OrderApiAdapter:
    """Factory function that instantiates concrete adapters, injects them
    into the core OrderService, and returns the driving API adapter."""
    product_repo = InMemoryProductRepository()
    order_repo = InMemoryOrderRepository()
    customer_repo = InMemoryCustomerRepository()
    notifier = ConsoleEmailNotifier()
    payment = SimplePaymentGatewayAdapter()

    product_repo.save(Product(product_id="p1", name="Widget", unit_price=9.99, stock_quantity=50))
    product_repo.save(Product(product_id="p2", name="Gadget", unit_price=19.99, stock_quantity=5))
    customer_repo.add_customer(Customer(customer_id="c1", name="Alice", email="alice@example.com"))

    service = OrderService(product_repo, order_repo, customer_repo, payment, notifier)
    return OrderApiAdapter(service)


def main():
    """Demonstrate the wired order placement feature end to end."""
    api = build_order_api()

    response = api.handle_place_order_request(
        {"customer_id": "c1", "items": {"p1": 2, "p2": 1}}
    )
    print("Place order response:", response)

    if response["status"] == 201:
        get_response = api.handle_get_order_request(response["order_id"])
        print("Get order response:", get_response)

    bad_response = api.handle_place_order_request(
        {"customer_id": "unknown", "items": {"p1": 1}}
    )
    print("Bad order response:", bad_response)


if __name__ == "__main__":
    main()
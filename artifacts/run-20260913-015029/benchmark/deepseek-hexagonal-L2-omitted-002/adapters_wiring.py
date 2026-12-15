"""Composition root: the only place that wires ports to adapters.

Holds only factory functions and no business logic.
"""
from adapters_memory import InMemoryOrderRepository, FakePaymentGateway
from adapters_cli import OrderCli
from core_service import OrderService


def build_repository():
    """Return the concrete order repository adapter."""
    return InMemoryOrderRepository()


def build_payment_gateway():
    """Return the concrete payment gateway adapter."""
    return FakePaymentGateway()


def build_order_service():
    """Construct the service wired to the chosen adapters."""
    return OrderService(
        repository=build_repository(),
        payments=build_payment_gateway(),
    )


def build_cli():
    """Construct the inbound CLI adapter around a fully wired service."""
    return OrderCli(service=build_order_service())


if __name__ == "__main__":
    cli = build_cli()
    for line in cli.run([
        "create order-1 cust-42",
        "add order-1 widget 500 3",
        "add order-1 gadget 250 2",
        "place order-1",
        "show order-1",
    ]):
        print(line)
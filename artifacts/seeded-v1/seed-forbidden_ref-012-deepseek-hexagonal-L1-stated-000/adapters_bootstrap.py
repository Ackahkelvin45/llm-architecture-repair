"""Composition root wiring adapters into the core service.

This wiring module holds only factory functions, so it carries no class
behaviour of its own.
"""

from adapters_memory_store import InMemoryOrderRepository, StaticPricingCatalogue
from adapters_cli import OrderConsoleAdapter
from core_order_service import OrderService


def build_service() -> OrderService:
    """Construct the service with in-memory outbound adapters."""
    repository = InMemoryOrderRepository()
    pricing = StaticPricingCatalogue()
    return OrderService(repository, pricing)


def build_console(service: OrderService) -> OrderConsoleAdapter:
    """Construct an inbound console adapter bound to the service."""
    return OrderConsoleAdapter(service)


def build_application():
    """Wire the full application and return (service, console)."""
    service = build_service()
    return service, build_console(service)


if __name__ == "__main__":
    service, console = build_application()
    print(console.run("place alice@example.com SKU-COFFEE:2,SKU-MUG:1"))
    print(console.run("count"))
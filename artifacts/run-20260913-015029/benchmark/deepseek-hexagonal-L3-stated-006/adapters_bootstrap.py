from __future__ import annotations

from adapters_memory import (
    ConsoleNotificationGateway,
    InMemoryInventoryRepository,
    InMemoryOrderRepository,
)
from core_service import OrderService


def build_order_service() -> OrderService:
    """Composition root wiring adapters into the core service."""
    order_repo = InMemoryOrderRepository()
    inventory_repo = InMemoryInventoryRepository(
        seed=[("SKU-1", 10), ("SKU-2", 5)]
    )
    notifier = ConsoleNotificationGateway()
    return OrderService(order_repo, inventory_repo, notifier)


def main() -> None:
    """Entry point exercising the wired application."""
    service = build_order_service()
    order = service.place_order("CUST-42", [("SKU-1", 2), ("SKU-2", 1)])
    print("Order total:", order.total())


if __name__ == "__main__":
    main()
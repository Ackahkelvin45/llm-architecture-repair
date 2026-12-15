"""Composition root: factory functions that wire core, ports and adapters."""

from adapters_external import ConsoleNotifier, FakePaymentGateway
from adapters_store import InMemoryOrderRepository
from core_service import OrderPlacementService


def build_order_service() -> OrderPlacementService:
    """Build an OrderPlacementService with in-memory driven adapters."""
    repository = InMemoryOrderRepository()
    payments = FakePaymentGateway()
    notifications = ConsoleNotifier()
    return OrderPlacementService(repository, payments, notifications)


def main() -> None:
    """Small demonstration of the wired-up order placement use case."""
    service = build_order_service()
    service.create_order("order-1", "customer-42")
    service.add_line_to_order("order-1", "SKU-ABC", 2, 1500)
    order = service.place_order("order-1")
    print(f"Order {order.order_id} status={order.status} "
          f"total={order.total().amount_cents} cents")


if __name__ == "__main__":
    main()
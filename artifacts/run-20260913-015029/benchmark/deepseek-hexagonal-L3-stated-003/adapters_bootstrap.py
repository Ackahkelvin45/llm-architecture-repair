"""Composition root wiring core services to adapters."""

from adapters_memory import InMemoryOrderStore
from adapters_payment import FakePaymentGateway
from core_service import OrderService
from ports_http import OrderResponse


def build_order_service() -> OrderService:
    """Wire a repository and gateway into an OrderService."""
    repository = InMemoryOrderStore()
    gateway = FakePaymentGateway()
    return OrderService(repository, gateway)


def to_response(order_id: str, total_cents: int) -> OrderResponse:
    """Wrap a result in the transport-neutral response type."""
    return OrderResponse(order_id=order_id, total_cents=total_cents, placed=True)


def demo() -> OrderResponse:
    """Run a small end-to-end example."""
    service = build_order_service()
    order_id = service.place_order("CUST-1", [("SKU-A", 2, 500), ("SKU-B", 1, 1500)])
    return to_response(order_id, 2500)


if __name__ == "__main__":
    response = demo()
    print(response.order_id, response.total_cents, response.placed)
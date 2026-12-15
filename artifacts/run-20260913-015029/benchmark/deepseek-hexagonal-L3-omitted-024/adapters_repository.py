"""Driven adapters: in-memory repository and stub payment gateway."""

from __future__ import annotations

from core_domain import Order
from ports_interfaces import OrderRepositoryPort, PaymentGatewayPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """Order repository storing orders in a dictionary in memory."""

    def __init__(self) -> None:
        """Initialise an empty store."""
        self._store: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order keyed by its id."""
        self._store[order.order_id] = order

    def find_by_id(self, order_id: str) -> Order | None:
        """Return the stored order, if any."""
        return self._store.get(order_id)


class FakePaymentGateway(PaymentGatewayPort):
    """Payment gateway that records charges without real processing."""

    def __init__(self) -> None:
        """Initialise an empty charge ledger."""
        self.charges: list[tuple[str, float]] = []

    def charge(self, customer_id: str, amount: float) -> str:
        """Record a charge and return a synthetic reference."""
        self.charges.append((customer_id, amount))
        return f"txn-{len(self.charges)}"
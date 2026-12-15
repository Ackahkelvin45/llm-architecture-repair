"""Infrastructure layer: concrete adapters for application ports."""

from typing import Dict, Optional
from uuid import uuid4

from application_gateway import OrderRepository, PaymentGateway
from domain_entity import Order


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port.

    Suitable for local development and tests; replaces a real database
    without leaking persistence details into the application layer.
    """

    def __init__(self) -> None:
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order keyed by its identifier."""
        self._store[str(order.id)] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Retrieve a stored order, if present."""
        return self._store.get(order_id)

    def next_identity(self) -> str:
        """Generate an opaque identifier."""
        return uuid4().hex


class FakePaymentGateway(PaymentGateway):
    """A stand-in payment provider for local runs."""

    def charge(self, order_id: str, amount: float, currency: str) -> str:
        """Simulate a successful charge and return a reference."""
        return f"pay_{order_id[:8]}_{amount:.2f}{currency}"
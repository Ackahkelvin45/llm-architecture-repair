"""Driven (outbound) adapters for the ports.

In-memory implementations used in tests and simple deployments. They
implement the abstract ports from ports_repository.
"""
from typing import Dict, List, Optional

from core_entity import Order
from ports_repository import OrderRepositoryPort, PaymentGatewayPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """A dictionary-backed implementation of the order repository port."""

    def __init__(self) -> None:
        """Start with an empty in-memory store."""
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order, overwriting any prior version."""
        self._orders[order.order_id] = order

    def get_by_id(self, order_id: str) -> Optional[Order]:
        """Return a stored order or None."""
        return self._orders.get(order_id)

    def list_all(self) -> List[Order]:
        """Return every stored order."""
        return list(self._orders.values())


class FakePaymentGateway(PaymentGatewayPort):
    """A payment gateway that always succeeds and records charges."""

    def __init__(self) -> None:
        """Initialise an empty ledger of charges."""
        self.charges: List[tuple] = []
        self._counter = 0

    def charge(self, customer_id: str, amount_cents: int) -> str:
        """Record a charge and return a synthetic confirmation id."""
        self._counter += 1
        confirmation = f"pay-{self._counter}"
        self.charges.append((customer_id, amount_cents, confirmation))
        return confirmation
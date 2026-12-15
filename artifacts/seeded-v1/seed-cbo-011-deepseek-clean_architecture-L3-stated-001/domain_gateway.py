"""Domain-level interfaces (ports) for outward dependencies.

The domain declares what it needs from the outside world without
knowing anything about how those needs are fulfilled.

properties: external
"""

from __future__ import annotations

from typing import Protocol

from domain_entity import Order


class PaymentGateway(Protocol):
    """External payment integration boundary.

    properties: external
    """

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Charge the customer and return a transaction reference."""
        ...


class OrderRepository(Protocol):
    """Persistence boundary declared by the domain.

    properties: external
    """

    def save(self, order: Order) -> None:
        ...

    def get(self, order_id: str) -> Order:
        ...
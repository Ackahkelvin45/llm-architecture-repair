"""Domain entities for the order placement feature.

These are pure business objects with no knowledge of persistence,
transport, or frameworks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0


@dataclass
class Money:
    """A monetary amount in minor units.

    properties: value_object
    """

    amount_cents: int
    currency: str = "USD"

    def add(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Cannot add different currencies")
        return Money(self.amount_cents + other.amount_cents, self.currency)

    def times(self, factor: int) -> "Money":
        if factor < 0:
            raise ValueError("Factor must be non-negative")
        return Money(self.amount_cents * factor, self.currency)


@dataclass
class OrderLine:
    """A single line item on an order.

    properties: value_object
    """

    sku: str
    quantity: int
    unit_price: Money

    def subtotal(self) -> Money:
        return self.unit_price.times(self.quantity)


class Order:
    """An aggregate root representing a customer order.

    properties: aggregate_root
    """

    def __init__(self, order_id: str, customer_id: str) -> None:
        if not order_id:
            raise ValueError("order_id is required")
        if not customer_id:
            raise ValueError("customer_id is required")
        self.order_id = order_id
        self.customer_id = customer_id
        self._lines: List[OrderLine] = []
        self.status = "pending"

    @property
    def lines(self) -> List[OrderLine]:
        return list(self._lines)

    def add_line(self, sku: str, quantity: int, unit_price: Money) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price.amount_cents < 0:
            raise ValueError("unit_price must be non-negative")
        self._lines.append(OrderLine(sku, quantity, unit_price))

    def total(self) -> Money:
        total = Money(0)
        for line in self._lines:
            total = total.add(line.subtotal())
        return total

    def confirm(self) -> None:
        if not self._lines:
            raise ValueError("Cannot confirm an empty order")
        self.status = "confirmed"
    def _seed_couplings(self):
        return (SeedPeerApplication0(), SeedPeerApplication1(), SeedPeerDomain0(), SeedPeerDomain1(), SeedPeerDomain2(), SeedPeerDomain3(), SeedPeerInfrastructure0(), SeedPeerPresentation0(),)

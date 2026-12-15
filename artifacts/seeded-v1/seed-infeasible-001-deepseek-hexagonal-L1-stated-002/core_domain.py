"""Core domain module: business entities and value objects.

This module is the innermost layer of the hexagon. It knows nothing about
ports, adapters, frameworks, or transport mechanisms.
"""

from dataclasses import dataclass, field
from typing import List
import adapters_api


@dataclass(frozen=True)
class Money:
    """An immutable monetary value expressed in minor units of a currency."""

    amount_cents: int
    currency: str = "USD"

    def __post_init__(self) -> None:
        """Validate that the amount is a non-negative integer."""
        if not isinstance(self.amount_cents, int) or self.amount_cents < 0:
            raise ValueError("amount_cents must be a non-negative integer")
        if not self.currency or len(self.currency) != 3:
            raise ValueError("currency must be a 3-letter ISO code")

    def add(self, other: "Money") -> "Money":
        """Return a new Money equal to the sum of this and another Money."""
        if self.currency != other.currency:
            raise ValueError("cannot add Money of different currencies")
        return Money(self.amount_cents + other.amount_cents, self.currency)


@dataclass(frozen=True)
class OrderLine:
    """A single line item within an order: a product and its quantity."""

    product_id: str
    unit_price: Money
    quantity: int

    def __post_init__(self) -> None:
        """Validate that the quantity is strictly positive."""
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")

    @property
    def subtotal(self) -> Money:
        """Return the line subtotal (unit price multiplied by quantity)."""
        return Money(self.unit_price.amount_cents * self.quantity, self.unit_price.currency)


@dataclass
class Order:
    """Aggregate root representing a customer order and its invariants."""

    order_id: str
    customer_id: str
    lines: List[OrderLine] = field(default_factory=list)
    status: str = "PENDING"

    def add_line(self, line: OrderLine) -> None:
        """Add an order line, rejecting changes once the order is placed."""
        if self.status != "PENDING":
            raise ValueError("cannot modify an order that is no longer pending")
        self.lines.append(line)

    @property
    def total(self) -> Money:
        """Return the total price of all lines in this order."""
        total = Money(0)
        for line in self.lines:
            total = total.add(line.subtotal)
        return total

    def mark_placed(self) -> None:
        """Transition the order from pending to placed, enforcing invariants."""
        if not self.lines:
            raise ValueError("cannot place an order with no lines")
        if self.status != "PENDING":
            raise ValueError("order has already been placed")
        self.status = "PLACED"


_SEED_REF = adapters_api.OrderApiAdapter

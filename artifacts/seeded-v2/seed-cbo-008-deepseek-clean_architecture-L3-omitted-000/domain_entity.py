"""Domain entities and value objects for the order placement feature.

This module is the innermost layer: it knows nothing about persistence,
frameworks, or transport. It contains pure business rules.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List


class OrderStatus(Enum):
    """Lifecycle states an order may occupy."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


@dataclass(frozen=True)
class Money:
    """An immutable amount of money expressed in minor currency units."""

    amount_cents: int
    currency: str = "EUR"

    def __post_init__(self) -> None:
        if self.amount_cents < 0:
            raise DomainError("Money cannot be negative")
        if not self.currency:
            raise DomainError("Currency is required")

    def times(self, quantity: int) -> "Money":
        """Return a new Money representing this amount multiplied."""
        if quantity < 0:
            raise DomainError("Quantity cannot be negative")
        return Money(self.amount_cents * quantity, self.currency)

    def __add__(self, other: "Money") -> "Money":
        """Add two Money values, requiring matching currencies."""
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise DomainError("Cannot add Money with different currencies")
        return Money(self.amount_cents + other.amount_cents, self.currency)


@dataclass(frozen=True)
class OrderLine:
    """A single product line within an order, with its own invariants."""

    product_id: str
    unit_price: Money
    quantity: int

    def __post_init__(self) -> None:
        if not self.product_id:
            raise DomainError("Order line requires a product id")
        if self.quantity <= 0:
            raise DomainError("Order line quantity must be positive")

    @property
    def subtotal(self) -> Money:
        """Total cost of this line, unit price times quantity."""
        return self.unit_price.times(self.quantity)


@dataclass
class Order:
    """Aggregate root representing a customer order and its invariants."""

    order_id: str
    customer_id: str
    lines: List[OrderLine] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING

    def __post_init__(self) -> None:
        if not self.order_id:
            raise DomainError("Order requires an id")
        if not self.customer_id:
            raise DomainError("Order requires a customer id")

    def add_line(self, line: OrderLine) -> None:
        """Append a line, rejecting writes to a non-pending order."""
        if self.status is not OrderStatus.PENDING:
            raise DomainError("Cannot modify a non-pending order")
        self.lines.append(line)

    def total(self) -> Money:
        """Sum all line subtotals into a single Money total."""
        total = Money(0)
        for line in self.lines:
            total = total + line.subtotal
        return total

    def confirm(self) -> None:
        """Transition a pending, non-empty order into the confirmed state."""
        if self.status is not OrderStatus.PENDING:
            raise DomainError("Only pending orders can be confirmed")
        if not self.lines:
            raise DomainError("Cannot confirm an empty order")
        self.status = OrderStatus.CONFIRMED
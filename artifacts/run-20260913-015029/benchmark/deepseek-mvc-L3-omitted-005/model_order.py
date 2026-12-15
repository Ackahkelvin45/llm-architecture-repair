"""Domain model for order placement.

This module holds the pure business data and invariants for an Order and its
OrderLine items. It knows nothing about persistence or HTTP.
"""

from dataclasses import dataclass, field
from typing import List
from decimal import Decimal


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


@dataclass
class OrderLine:
    """A single line item within an order: a product, quantity and unit price."""

    product_id: str
    quantity: int
    unit_price: Decimal

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise DomainError("quantity must be positive")
        if self.unit_price < 0:
            raise DomainError("unit_price cannot be negative")

    @property
    def subtotal(self) -> Decimal:
        """Return quantity multiplied by unit price for this line."""
        return self.unit_price * self.quantity


@dataclass
class Order:
    """An order aggregate that enforces line-level invariants and totals."""

    order_id: str
    customer_id: str
    lines: List[OrderLine] = field(default_factory=list)
    placed: bool = False

    def add_line(self, product_id: str, quantity: int, unit_price: Decimal) -> OrderLine:
        """Create and append a new order line, returning it."""
        line = OrderLine(product_id=product_id, quantity=quantity, unit_price=unit_price)
        self.lines.append(line)
        return line

    def total(self) -> Decimal:
        """Return the sum of all line subtotals."""
        return sum((line.subtotal for line in self.lines), Decimal("0"))

    def mark_placed(self) -> None:
        """Transition the order into the placed state, validating contents."""
        if not self.lines:
            raise DomainError("cannot place an empty order")
        self.placed = True
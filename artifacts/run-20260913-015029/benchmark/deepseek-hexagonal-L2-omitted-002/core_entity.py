"""Domain entities of the ordering core.

Pure business objects with no knowledge of databases, HTTP, or payments
as concrete technologies. They carry behaviour tied to the domain.
"""
from dataclasses import dataclass, field
from typing import List


class OrderLine:
    """A single line item within an order: a product and a quantity."""

    def __init__(self, product_id: str, unit_price_cents: int, quantity: int):
        """Create an order line, validating price and quantity."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price_cents < 0:
            raise ValueError("unit_price_cents must be non-negative")
        self.product_id = product_id
        self.unit_price_cents = unit_price_cents
        self.quantity = quantity

    def subtotal_cents(self) -> int:
        """Return the line total in cents."""
        return self.unit_price_cents * self.quantity


class Order:
    """An order aggregate that tracks its lines, status, and total price."""

    STATUS_PLACED = "PLACED"
    STATUS_PAID = "PAID"
    STATUS_CANCELLED = "CANCELLED"

    def __init__(self, order_id: str, customer_id: str):
        """Create a new, empty order in the PLACED state."""
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = self.STATUS_PLACED
        self.lines: List[OrderLine] = []

    def add_line(self, line: OrderLine) -> None:
        """Append a line to the order, rejecting paid/cancelled orders."""
        if self.status != self.STATUS_PLACED:
            raise ValueError("cannot modify an order that is not PLACED")
        self.lines.append(line)

    def total_cents(self) -> int:
        """Return the sum of all line subtotals in cents."""
        return sum(line.subtotal_cents() for line in self.lines)

    def mark_paid(self) -> None:
        """Transition the order to the PAID state."""
        if self.status != self.STATUS_PLACED:
            raise ValueError("only a PLACED order can be paid")
        self.status = self.STATUS_PAID

    def cancel(self) -> None:
        """Cancel a placed (but not yet paid) order."""
        if self.status != self.STATUS_PLACED:
            raise ValueError("only a PLACED order can be cancelled")
        self.status = self.STATUS_CANCELLED
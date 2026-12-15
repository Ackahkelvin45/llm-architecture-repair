"""Domain core: pure business entities and rules for order placement."""

from __future__ import annotations

from dataclasses import dataclass, field


class OrderLine:
    """A single line item inside an order with quantity and unit price."""

    def __init__(self, sku: str, quantity: int, unit_price: float) -> None:
        """Create an order line, validating quantity and price."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must be non-negative")
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> float:
        """Return the total price for this line."""
        return self.quantity * self.unit_price


class Order:
    """An order aggregate holding lines and computing totals."""

    def __init__(self, order_id: str, customer_id: str) -> None:
        """Create an empty order for a customer."""
        self.order_id = order_id
        self.customer_id = customer_id
        self.lines: list[OrderLine] = []
        self.placed = False

    def add_line(self, line: OrderLine) -> None:
        """Add a line to the order if it has not been placed yet."""
        if self.placed:
            raise ValueError("cannot modify a placed order")
        self.lines.append(line)

    def total(self) -> float:
        """Return the sum of all line subtotals."""
        return sum(line.subtotal() for line in self.lines)

    def place(self) -> None:
        """Mark the order as placed after validating it has lines."""
        if not self.lines:
            raise ValueError("cannot place an empty order")
        self.placed = True


class DomainError(Exception):
    """Raised when a domain rule is violated."""
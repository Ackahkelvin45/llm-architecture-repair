"""Domain model for order placement.

This module contains the pure business entities and the business rules that
govern them. It has no knowledge of persistence, HTTP, or any framework.
"""

from dataclasses import dataclass, field
from typing import List


class OrderLine:
    """A single line item in an order: a product, a quantity and a price."""

    def __init__(self, product_id: str, quantity: int, unit_price: float) -> None:
        """Create an order line, validating quantity and price.

        Args:
            product_id: Unique identifier of the product being ordered.
            quantity: Number of units ordered; must be positive.
            unit_price: Price per unit; must not be negative.
        """
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must not be negative")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self) -> float:
        """Return the line total (quantity times unit price)."""
        return self.quantity * self.unit_price


class Order:
    """An aggregate representing a customer order and its business rules."""

    def __init__(self, order_id: str, customer_id: str) -> None:
        """Create an empty order for a given customer."""
        self.order_id = order_id
        self.customer_id = customer_id
        self._lines: List[OrderLine] = []
        self.status = "DRAFT"

    @property
    def lines(self) -> List[OrderLine]:
        """Return a copy of the order's line items."""
        return list(self._lines)

    def add_line(self, line: OrderLine) -> None:
        """Add a line item; only draft orders may be modified."""
        if self.status != "DRAFT":
            raise ValueError("cannot modify a submitted order")
        self._lines.append(line)

    @property
    def total(self) -> float:
        """Return the order total across all line items."""
        return sum(line.subtotal for line in self._lines)

    def submit(self) -> None:
        """Transition the order to SUBMITTED, enforcing business invariants."""
        if self.status != "DRAFT":
            raise ValueError("order has already been submitted")
        if not self._lines:
            raise ValueError("cannot submit an empty order")
        self.status = "SUBMITTED"
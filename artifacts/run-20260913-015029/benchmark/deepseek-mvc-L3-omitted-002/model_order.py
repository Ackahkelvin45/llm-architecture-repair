"""Domain model for order placement.

This module holds the entities and value objects of the order domain.
It knows nothing about HTTP, storage, or the user interface.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class OrderLine:
    """A single line in an order: a product and how many were bought."""

    sku: str
    quantity: int
    unit_price_cents: int

    def line_total_cents(self) -> int:
        """Return the total price of this line in cents."""
        return self.quantity * self.unit_price_cents


class Order:
    """An aggregate representing a customer order.

    Encapsulates the rules for adding lines and computing totals so that
    no other layer needs to duplicate that logic.
    """

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self._lines: List[OrderLine] = []

    @property
    def lines(self) -> List[OrderLine]:
        """Return an immutable-ish view of the order lines."""
        return list(self._lines)

    def add_line(self, sku: str, quantity: int, unit_price_cents: int) -> OrderLine:
        """Validate and append a new line to the order.

        Raises:
            ValueError: if quantity is not positive or the price is negative.
        """
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price_cents < 0:
            raise ValueError("unit_price_cents must not be negative")
        line = OrderLine(sku=sku, quantity=quantity, unit_price_cents=unit_price_cents)
        self._lines.append(line)
        return line

    def total_cents(self) -> int:
        """Return the sum of all line totals in cents."""
        return sum(line.line_total_cents() for line in self._lines)

    def is_empty(self) -> bool:
        """Return True when the order has no lines."""
        return len(self._lines) == 0
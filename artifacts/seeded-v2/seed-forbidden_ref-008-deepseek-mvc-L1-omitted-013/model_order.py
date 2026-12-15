"""Domain model for order placement.

The model layer owns business data and the rules that protect it. It knows
nothing about HTTP, storage engines or controllers.
"""

from dataclasses import dataclass, field
from typing import List


class OrderLine:
    """A single item on an order, with a positive quantity and unit price."""

    def __init__(self, sku: str, unit_price_cents: int, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price_cents < 0:
            raise ValueError("unit_price_cents must not be negative")
        self.sku = sku
        self.unit_price_cents = unit_price_cents
        self.quantity = quantity

    def subtotal_cents(self) -> int:
        """Return the line total in cents."""
        return self.unit_price_cents * self.quantity


@dataclass
class Order:
    """An order aggregate: a customer reference plus its order lines."""

    order_id: str
    customer_id: str
    lines: List[OrderLine] = field(default_factory=list)

    def add_line(self, line: OrderLine) -> None:
        """Append a line to the order."""
        self.lines.append(line)

    def total_cents(self) -> int:
        """Return the order total in cents."""
        return sum(line.subtotal_cents() for line in self.lines)

    def is_empty(self) -> bool:
        """Report whether the order has no lines."""
        return len(self.lines) == 0
"""Domain model for order placement.

This module contains the core business entities and the in-memory
representation of an order. It knows nothing about HTTP or persistence
frameworks, keeping the domain pure.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List


@dataclass
class OrderLine:
    """A single line item inside an order.

    Holds the product identifier, quantity and unit price, and can compute
    its own subtotal.
    """

    product_id: str
    quantity: int
    unit_price: float

    def subtotal(self) -> float:
        """Return the price of this line (quantity times unit price)."""
        return self.quantity * self.unit_price


@dataclass
class Order:
    """An order aggregate intended for persistence and presentation.

    Collects order lines, tracks the customer, and exposes the calculated
    total. Mutating helpers keep invariants local to the model.
    """

    order_id: str
    customer: str
    lines: List[OrderLine] = field(default_factory=list)
    status: str = "pending"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def add_line(self, line: OrderLine) -> None:
        """Append an order line to this order."""
        if line.quantity <= 0:
            raise ValueError("quantity must be positive")
        self.lines.append(line)

    def total(self) -> float:
        """Return the sum of all line subtotals."""
        return sum(line.subtotal() for line in self.lines)

    def mark_placed(self) -> None:
        """Transition the order into the placed state."""
        self.status = "placed"
"""Domain model for order placement."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderLine:
    """A single line item within an order."""

    sku: str
    quantity: int
    unit_price: float

    @property
    def subtotal(self) -> float:
        """Return the line subtotal (quantity times unit price)."""
        return self.quantity * self.unit_price


@dataclass
class Order:
    """Aggregate representing a customer order."""

    order_id: str
    customer: str
    lines: List[OrderLine] = field(default_factory=list)
    status: str = "draft"

    def add_line(self, line: OrderLine) -> None:
        """Append a line item to the order."""
        self.lines.append(line)

    @property
    def total(self) -> float:
        """Return the order total across all lines."""
        return sum(line.subtotal for line in self.lines)

    @property
    def item_count(self) -> int:
        """Return the total number of units in the order."""
        return sum(line.quantity for line in self.lines)


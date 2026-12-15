"""Domain entities for the order placement feature."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderLine:
    """A single line item inside an order (product id, quantity, unit price)."""

    product_id: str
    quantity: int
    unit_price: float

    def line_total(self) -> float:
        """Return the monetary total for this line."""
        return self.quantity * self.unit_price


@dataclass
class Order:
    """Represents a customer order as an aggregate of order lines."""

    order_id: str
    customer_id: str
    lines: List[OrderLine] = field(default_factory=list)
    status: str = "pending"

    def add_line(self, line: OrderLine) -> None:
        """Append a line item to the order."""
        self.lines.append(line)

    def total(self) -> float:
        """Return the monetary total of all lines in the order."""
        return sum(line.line_total() for line in self.lines)

    def mark_placed(self) -> None:
        """Transition the order into the placed state."""
        self.status = "placed"
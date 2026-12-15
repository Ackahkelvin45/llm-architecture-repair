"""Domain model for the order placement feature."""

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class OrderLine:
    """A single line item on an order, referencing a product and quantity."""

    product_id: str
    quantity: int
    unit_price: float

    def subtotal(self) -> float:
        """Return the price of this line (unit price multiplied by quantity)."""
        return self.unit_price * self.quantity


class Order:
    """Aggregate root representing a customer order and its business rules."""

    def __init__(self, order_id: str, customer_id: str) -> None:
        """Create an empty order for the given customer."""
        self.order_id = order_id
        self.customer_id = customer_id
        self.lines: List[OrderLine] = []
        self.status = "draft"

    def add_line(self, product_id: str, quantity: int, unit_price: float) -> None:
        """Append a line item, rejecting non-positive quantities."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.lines.append(OrderLine(product_id, quantity, unit_price))

    def total(self) -> float:
        """Return the sum of all line subtotals."""
        return sum(line.subtotal() for line in self.lines)

    def mark_placed(self) -> None:
        """Transition the order into the placed state."""
        if not self.lines:
            raise ValueError("cannot place an empty order")
        self.status = "placed"

    def is_valid(self) -> bool:
        """Return True when the order has at least one line."""
        return len(self.lines) > 0
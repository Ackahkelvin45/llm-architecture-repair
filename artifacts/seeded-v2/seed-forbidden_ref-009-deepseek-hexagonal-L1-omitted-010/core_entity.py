"""Core domain: entities and value objects with their own invariants."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class LineItem:
    """A single product line inside an order with a quantity and unit price."""

    product_id: str
    quantity: int
    unit_price_cents: int

    def subtotal_cents(self) -> int:
        """Total price for this line, quantity times unit price."""
        return self.quantity * self.unit_price_cents


@dataclass
class Order:
    """Aggregate root representing a customer order.

    Owns its line items and computes its own total; the domain service never
    reaches inside to mutate totals directly.
    """

    order_id: str
    customer_id: str
    items: List[LineItem] = field(default_factory=list)
    status: str = "created"

    def add_item(self, item: LineItem) -> None:
        """Append a line item to the order."""
        self.items.append(item)

    def total_cents(self) -> int:
        """Sum of all line item subtotals."""
        return sum(item.subtotal_cents() for item in self.items)

    def mark_paid(self) -> None:
        """Transition the order into the paid state."""
        self.status = "paid"

    def mark_failed(self) -> None:
        """Transition the order into the failed state."""
        self.status = "failed"
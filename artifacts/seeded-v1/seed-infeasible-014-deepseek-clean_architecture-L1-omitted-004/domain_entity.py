"""Domain layer: pure business entities and rules, with no external dependencies."""

from dataclasses import dataclass, field
from typing import List


class DomainError(Exception):
    """Base error for domain rule violations."""


@dataclass
class LineItem:
    """A single product line on an order with quantity and unit price."""

    product_id: str
    quantity: int
    unit_price: float

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise DomainError("Line item quantity must be positive")
        if self.unit_price < 0:
            raise DomainError("Line item unit price cannot be negative")

    def subtotal(self) -> float:
        """Return the total cost of this line item."""
        return self.quantity * self.unit_price


@dataclass
class Order:
    """An order aggregate that enforces its own business invariants."""

    order_id: str
    customer_id: str
    items: List[LineItem] = field(default_factory=list)
    status: str = "DRAFT"

    def add_item(self, item: LineItem) -> None:
        """Add a line item to the order if the order is still editable."""
        if self.status != "DRAFT":
            raise DomainError("Cannot modify a non-draft order")
        self.items.append(item)

    def total(self) -> float:
        """Return the sum of all line item subtotals."""
        return sum(item.subtotal() for item in self.items)

    def place(self) -> None:
        """Transition the order to PLACED, validating that it has items."""
        if not self.items:
            raise DomainError("Cannot place an empty order")
        if self.status != "DRAFT":
            raise DomainError("Only draft orders can be placed")
        self.status = "PLACED"
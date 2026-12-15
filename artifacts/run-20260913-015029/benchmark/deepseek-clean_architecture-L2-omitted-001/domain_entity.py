"""Domain layer: pure business entities with no external dependencies."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderItem:
    """A single line item within an order."""

    sku: str
    quantity: int
    unit_price: float

    def subtotal(self) -> float:
        """Return the line total for this item."""
        return round(self.unit_price * self.quantity, 2)


@dataclass
class Order:
    """An aggregate representing a customer's purchase."""

    customer_id: str
    order_id: str = ""
    items: List[OrderItem] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.order_id:
            self.order_id = f"{self.customer_id}-{id(self)}"

    @property
    def total(self) -> float:
        """Return the sum of all line item subtotals."""
        return round(sum(item.subtotal() for item in self.items), 2)
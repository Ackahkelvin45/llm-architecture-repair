"""Domain layer: enterprise-wide business rules and entities."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List
from uuid import UUID, uuid4


class OrderItem:
    """A single line item belonging to an order.

    This is a pure domain value object with no knowledge of storage or
    transport concerns.
    """

    def __init__(self, product_id: str, name: str, unit_price: float, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price cannot be negative")
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity

    @property
    def subtotal(self) -> float:
        """Total price for this line item."""
        return round(self.unit_price * self.quantity, 2)


@dataclass
class Order:
    """Aggregate root representing a customer order."""

    customer_id: str
    currency: str = "USD"
    id: UUID = field(default_factory=uuid4)
    items: List[OrderItem] = field(default_factory=list)
    status: str = "DRAFT"
    created_at: datetime = field(default_factory=datetime.utcnow)

    def add_item(self, item: OrderItem) -> None:
        """Attach a line item to the order, enforcing business rules."""
        if self.status != "DRAFT":
            raise ValueError("cannot modify an order that is not in DRAFT state")
        self.items.append(item)

    @property
    def total(self) -> float:
        """Sum of all line item subtotals."""
        return round(sum(item.subtotal for item in self.items), 2)

    def place(self) -> None:
        """Transition the order from DRAFT to PLACED."""
        if self.status != "DRAFT":
            raise ValueError(f"order cannot be placed from state {self.status}")
        if not self.items:
            raise ValueError("cannot place an empty order")
        self.status = "PLACED"


class DomainError(Exception):
    """Raised when a domain invariant is violated."""
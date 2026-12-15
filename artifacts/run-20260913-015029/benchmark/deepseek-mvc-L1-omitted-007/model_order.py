"""Domain model for the order placement feature.

This module contains the pure business entities and value objects. It has no
knowledge of persistence, web frameworks, or any other infrastructure.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class OrderLine:
    """An immutable value object representing one line item of an order."""

    product_id: str
    quantity: int
    unit_price_cents: int

    def subtotal_cents(self) -> int:
        """Return the total price in cents for this line."""
        return self.quantity * self.unit_price_cents


class Order:
    """A mutable aggregate root representing a customer order."""

    def __init__(self, order_id: str, customer_id: str) -> None:
        """Create a new, empty order for the given customer."""
        self.order_id = order_id
        self.customer_id = customer_id
        self._lines: list[OrderLine] = []
        self.status = "draft"

    @property
    def lines(self) -> list[OrderLine]:
        """Return a copy of the order lines so callers cannot mutate state."""
        return list(self._lines)

    def add_line(self, product_id: str, quantity: int, unit_price_cents: int) -> None:
        """Add a line item, rejecting non-positive quantities or prices."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price_cents <= 0:
            raise ValueError("unit_price_cents must be positive")
        self._lines.append(OrderLine(product_id, quantity, unit_price_cents))

    def total_cents(self) -> int:
        """Return the order total in cents across all lines."""
        return sum(line.subtotal_cents() for line in self._lines)

    def confirm(self) -> None:
        """Move the order to the confirmed state, if it has any lines."""
        if not self._lines:
            raise ValueError("cannot confirm an empty order")
        self.status = "confirmed"


@dataclass
class Customer:
    """A customer with a running loyalty balance in cents."""

    customer_id: str
    name: str
    loyalty_balance_cents: int = 0
    orders: list[Order] = field(default_factory=list)
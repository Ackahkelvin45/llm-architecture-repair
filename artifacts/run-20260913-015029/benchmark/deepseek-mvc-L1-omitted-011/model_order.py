"""Domain model for orders.

This module contains the pure domain objects. It knows nothing about
persistence, HTTP, or presentation. All behaviour around an order's
validity and totals lives here.
"""

from dataclasses import dataclass, field


class OrderItem:
    """A single line item within an order."""

    def __init__(self, sku: str, name: str, unit_price_cents: int, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price_cents < 0:
            raise ValueError("unit_price_cents must not be negative")
        self.sku = sku
        self.name = name
        self.unit_price_cents = unit_price_cents
        self.quantity = quantity

    @property
    def line_total_cents(self) -> int:
        """Total price of this line item in cents."""
        return self.unit_price_cents * self.quantity


class Order:
    """An order aggregate that holds items and computes its totals."""

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self._items: list[OrderItem] = []
        self.status = "draft"

    def add_item(self, item: OrderItem) -> None:
        """Add an item to the order, guarding against drafts only."""
        if self.status != "draft":
            raise ValueError("cannot modify a non-draft order")
        self._items.append(item)

    @property
    def items(self) -> list[OrderItem]:
        """Read-only view of the order items."""
        return list(self._items)

    @property
    def total_cents(self) -> int:
        """Sum of all line totals in cents."""
        return sum(item.line_total_cents for item in self._items)

    def place(self) -> None:
        """Transition the order from draft to placed."""
        if not self._items:
            raise ValueError("cannot place an empty order")
        if self.status != "draft":
            raise ValueError("order has already been placed")
        self.status = "placed"

    def to_dict(self) -> dict:
        """Serialise the order into a plain dictionary."""
        return {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "status": self.status,
            "total_cents": self.total_cents,
            "items": [
                {
                    "sku": i.sku,
                    "name": i.name,
                    "unit_price_cents": i.unit_price_cents,
                    "quantity": i.quantity,
                    "line_total_cents": i.line_total_cents,
                }
                for i in self._items
            ],
        }
"""Domain layer: the core business entities for order placement.

This module is pure business logic. It must never import the
application, presentation, or infrastructure layers.
"""

import uuid
from typing import List


class OrderLine:
    """A single priced line within an order.

    Encapsulates the quantity and unit price of one stock item and
    exposes the computed line total.
    """

    def __init__(self, sku: str, quantity: int, unit_price: float) -> None:
        """Validate and store the line-item details."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must not be negative")

        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def line_total(self) -> float:
        """Return the total cost of this line."""
        return round(self.quantity * self.unit_price, 2)


class Order:
    """Aggregate root representing a customer order.

    Owns the collection of line items and enforces the invariants of an
    order, such as always having a customer and a computable total.
    """

    def __init__(self, customer_id: str) -> None:
        """Create an empty order for the given customer."""
        if not customer_id:
            raise ValueError("customer_id must not be empty")

        self.order_id = str(uuid.uuid4())
        self.customer_id = customer_id
        self._lines: List[OrderLine] = []

    def add_line_item(self, sku: str, quantity: int, unit_price: float) -> None:
        """Append a validated line item to the order."""
        self._lines.append(OrderLine(sku=sku, quantity=quantity, unit_price=unit_price))

    @property
    def lines(self) -> List[OrderLine]:
        """Return an immutable-style copy of the order's lines."""
        return list(self._lines)

    @property
    def total(self) -> float:
        """Return the sum of all line totals."""
        return round(sum(line.line_total for line in self._lines), 2)
"""Domain entities and value objects for order placement.

This module is the innermost layer of the hexagon. It knows nothing about
persistence, HTTP or any other external concern.
"""


class OrderLine:
    """A single line item inside an order."""

    def __init__(self, sku: str, quantity: int, unit_price: float) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must not be negative")
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> float:
        """Return the line total (quantity multiplied by unit price)."""
        return self.quantity * self.unit_price


class Order:
    """An order aggregate root holding lines and placement state."""

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self.lines: list[OrderLine] = []
        self.placed = False

    def add_line(self, line: OrderLine) -> None:
        """Append a line to the order before it is placed."""
        if self.placed:
            raise ValueError("cannot modify a placed order")
        self.lines.append(line)

    def total(self) -> float:
        """Return the sum of all line subtotals."""
        return sum(line.subtotal() for line in self.lines)

    def place(self) -> None:
        """Mark the order as placed, validating it has content."""
        if not self.lines:
            raise ValueError("cannot place an empty order")
        self.placed = True
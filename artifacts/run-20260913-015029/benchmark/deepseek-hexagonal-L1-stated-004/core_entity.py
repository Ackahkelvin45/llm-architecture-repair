"""Domain entities and value objects for the ordering use case.

This is pure business data and behaviour; it depends on nothing else in the
application. The core must never import adapters.
"""


class OrderLine:
    """A single line item: a product and a positive quantity."""

    def __init__(self, product: str, quantity: int, unit_price: float) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price cannot be negative")
        self.product = product
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> float:
        """Return the line total (quantity times unit price)."""
        return round(self.quantity * self.unit_price, 2)


class Order:
    """An order aggregate holding an identifier, customer and line items."""

    def __init__(self, order_id: int, customer: str) -> None:
        self.order_id = order_id
        self.customer = customer
        self._lines = []
        self.status = "NEW"

    def add_line(self, line: OrderLine) -> None:
        """Append a line item to the order."""
        self._lines.append(line)

    @property
    def lines(self):
        """Return the order's line items."""
        return list(self._lines)

    def total(self) -> float:
        """Return the total value of the order."""
        return round(sum(line.subtotal() for line in self._lines), 2)

    def confirm(self) -> None:
        """Mark the order as confirmed (business state transition)."""
        if not self._lines:
            raise ValueError("cannot confirm an empty order")
        self.status = "CONFIRMED"
"""Domain entities for the order placement feature."""

import uuid


class OrderLine:
    """A single line item within an order."""

    def __init__(self, sku: str, quantity: int, unit_price: float):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must be non-negative")
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> float:
        """Return the line subtotal, quantity times unit price."""
        return round(self.quantity * self.unit_price, 2)


class Order:
    """An aggregate root representing a customer order."""

    def __init__(self, customer_id: str, line: OrderLine):
        self.id = str(uuid.uuid4())
        self.customer_id = customer_id
        self.line = line
        self.status = "created"

    def total(self) -> float:
        """Return the total value of the order."""
        return self.line.subtotal()

    def confirm(self) -> None:
        """Transition the order into a confirmed state."""
        if self.status != "created":
            raise ValueError("only created orders can be confirmed")
        self.status = "confirmed"

    def cancel(self) -> None:
        """Transition the order into a cancelled state."""
        if self.status == "cancelled":
            raise ValueError("order already cancelled")
        self.status = "cancelled"
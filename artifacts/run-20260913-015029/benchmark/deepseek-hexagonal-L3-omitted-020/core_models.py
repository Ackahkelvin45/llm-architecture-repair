"""Core domain models for the order placement feature."""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


class Product:
    """A purchasable item with a name and a unit price."""

    def __init__(self, product_id: str, name: str, unit_price: float) -> None:
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price

    def total_for(self, quantity: int) -> float:
        """Return the price for a given quantity of this product."""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        return round(self.unit_price * quantity, 2)


class OrderLine:
    """A single line item inside an order, referencing a product."""

    def __init__(self, product: Product, quantity: int) -> None:
        self.product = product
        self.quantity = quantity

    def subtotal(self) -> float:
        """Return the line subtotal using the product's pricing rules."""
        return self.product.total_for(self.quantity)


class Order:
    """An order aggregate holding customer lines and lifecycle state."""

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self.lines: List[OrderLine] = []
        self.status = "NEW"
        self.created_at = datetime.utcnow()

    def add_line(self, line: OrderLine) -> None:
        """Append a line item to the order."""
        self.lines.append(line)

    def total(self) -> float:
        """Compute the grand total across all lines."""
        return round(sum(line.subtotal() for line in self.lines), 2)

    def confirm(self) -> None:
        """Transition the order into the confirmed state."""
        if not self.lines:
            raise ValueError("Cannot confirm an empty order")
        self.status = "CONFIRMED"
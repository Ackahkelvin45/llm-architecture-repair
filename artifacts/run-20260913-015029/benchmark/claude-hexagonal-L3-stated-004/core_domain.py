"""Core domain entities for the order-placement feature.

This module has no outward dependencies: it must never import from the
ports or adapters layers.
"""

from dataclasses import dataclass, field
from typing import List
import uuid


class OrderItem:
    """Represents a single line item within an order.

    properties: immutable
    """

    def __init__(self, sku: str, quantity: int, unit_price: float):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price cannot be negative")
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self) -> float:
        return self.quantity * self.unit_price


class Order:
    """Represents a customer order aggregate root.

    An Order owns a collection of OrderItem value objects and knows how
    to compute its own total. It contains no infrastructure concerns.
    """

    def __init__(self, customer_id: str, items: List[OrderItem]):
        if not items:
            raise ValueError("an order must contain at least one item")
        self.order_id = str(uuid.uuid4())
        self.customer_id = customer_id
        self.items = items
        self.status = "CREATED"

    @property
    def total(self) -> float:
        return sum(item.subtotal for item in self.items)

    def mark_confirmed(self):
        self.status = "CONFIRMED"


class OrderValidationError(Exception):
    """Raised when an order fails domain validation rules."""
    pass
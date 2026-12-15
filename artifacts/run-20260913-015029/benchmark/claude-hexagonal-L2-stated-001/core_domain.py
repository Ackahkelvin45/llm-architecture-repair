"""Domain module defining core order entities."""
from dataclasses import dataclass, field
from typing import List
import itertools

_id_counter = itertools.count(1)


@dataclass
class OrderItem:
    """Value object representing a single line item in an order.

    properties: immutable
    """
    product_id: str
    quantity: int
    unit_price: float

    def subtotal(self) -> float:
        return self.quantity * self.unit_price


@dataclass
class Order:
    """Core domain entity representing a customer order.

    properties: entity
    """
    customer_id: str
    items: List[OrderItem] = field(default_factory=list)
    order_id: int = field(default_factory=lambda: next(_id_counter))
    status: str = "PENDING"

    def total(self) -> float:
        return sum(item.subtotal() for item in self.items)

    def mark_confirmed(self) -> None:
        self.status = "CONFIRMED"
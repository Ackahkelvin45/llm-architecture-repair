"""Core domain module containing entities and value objects for the order
placement feature. This is the innermost layer of the hexagon and has no
dependencies on ports or adapters."""

from dataclasses import dataclass, field
from typing import List


class OrderStatus:
    """Enumeration-like class representing the possible lifecycle states
    of an Order aggregate."""
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"


@dataclass
class Product:
    """Represents a sellable product in the catalog."""
    product_id: str
    name: str
    unit_price: float
    stock_quantity: int


@dataclass
class OrderItem:
    """Represents a single line item within an order, referencing a
    product by id together with the quantity and price at order time."""
    product_id: str
    quantity: int
    unit_price: float

    def subtotal(self) -> float:
        """Return the monetary subtotal for this line item."""
        return self.unit_price * self.quantity


@dataclass
class Order:
    """Aggregate root representing a customer order and its current
    lifecycle status."""
    order_id: str
    customer_id: str
    items: List[OrderItem] = field(default_factory=list)
    status: str = OrderStatus.PENDING
    total_amount: float = 0.0

    def mark_confirmed(self) -> None:
        """Transition the order to the CONFIRMED status."""
        self.status = OrderStatus.CONFIRMED

    def mark_rejected(self) -> None:
        """Transition the order to the REJECTED status."""
        self.status = OrderStatus.REJECTED


@dataclass
class Customer:
    """Represents a customer entity able to place orders."""
    customer_id: str
    name: str
    email: str
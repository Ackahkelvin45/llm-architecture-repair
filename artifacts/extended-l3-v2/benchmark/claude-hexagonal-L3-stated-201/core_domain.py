from enum import Enum
from datetime import datetime


class OrderStatus(Enum):
    """Enumeration of the lifecycle states an Order can be in."""
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"


class OrderItem:
    """Represents a single purchasable line item inside an Order.

    Encapsulates quantity/price arithmetic used by the aggregate root.
    """

    def __init__(self, product_id, quantity, unit_price):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self):
        return self.quantity * self.unit_price


class Order:
    """Aggregate root representing a customer order and its invariants.

    properties: aggregate-root
    """

    def __init__(self, order_id, customer_id, items, status=OrderStatus.PENDING, created_at=None):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = status
        self.created_at = created_at or datetime.utcnow()

    @property
    def total(self):
        return sum(item.subtotal for item in self.items)

    def confirm(self):
        self.status = OrderStatus.CONFIRMED

    def reject(self):
        self.status = OrderStatus.REJECTED
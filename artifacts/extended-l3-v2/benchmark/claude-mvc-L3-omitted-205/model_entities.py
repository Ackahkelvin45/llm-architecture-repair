from datetime import datetime
from enum import Enum


class OrderStatus(Enum):
    """Enumerates the possible lifecycle states of an Order."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class User:
    """Represents a registered user of the platform."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash


class Product:
    """Represents a sellable product with stock tracking."""

    def __init__(self, product_id, name, price, stock):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id, quantity, unit_price):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self):
        return self.quantity * self.unit_price


class Order:
    """Represents a customer order composed of one or more order items."""

    def __init__(self, order_id, user_id, items, status=OrderStatus.PENDING, created_at=None):
        self.order_id = order_id
        self.user_id = user_id
        self.items = items
        self.status = status
        self.created_at = created_at or datetime.utcnow()

    @property
    def total(self):
        return sum(item.subtotal for item in self.items)
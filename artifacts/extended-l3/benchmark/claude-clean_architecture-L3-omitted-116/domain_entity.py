from enum import Enum
from domain_value_objects import Money


class OrderStatus(Enum):
    """Enumeration of possible order lifecycle states."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class Product:
    """Represents a sellable product with pricing and stock information."""

    def __init__(self, product_id, name, price: Money, stock_quantity):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock_quantity = stock_quantity

    def reserve(self, quantity):
        if quantity > self.stock_quantity:
            raise ValueError("insufficient stock")
        self.stock_quantity -= quantity


class Customer:
    """Represents a customer capable of placing orders."""

    def __init__(self, customer_id, name, address):
        self.customer_id = customer_id
        self.name = name
        self.address = address


class OrderItem:
    """A single line item within an order, referencing a product and quantity."""

    def __init__(self, product_id, quantity, unit_price: Money):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer's order and its business rules."""

    def __init__(self, order_id, customer_id, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def total(self) -> Money:
        if not self.items:
            return Money(0, "USD")
        total = Money(0, self.items[0].unit_price.currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def confirm(self):
        self.status = OrderStatus.CONFIRMED

    def cancel(self):
        self.status = OrderStatus.CANCELLED
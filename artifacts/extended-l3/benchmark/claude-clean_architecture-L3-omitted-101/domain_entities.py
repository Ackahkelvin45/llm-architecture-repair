"""Core domain entities: Product, Customer, OrderItem and Order."""

from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderError


class Product:
    """Represents a sellable product with a price and stock level."""

    def __init__(self, product_id: str, name: str, price: Money, stock_quantity: int):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock_quantity = stock_quantity

    def has_sufficient_stock(self, quantity: int) -> bool:
        return self.stock_quantity >= quantity

    def decrease_stock(self, quantity: int) -> None:
        if not self.has_sufficient_stock(quantity):
            raise ValueError("Cannot decrease stock below zero")
        self.stock_quantity -= quantity


class Customer:
    """Represents a customer who can place orders."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Represents a single line item within an Order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise InvalidOrderError("Order item quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Represents a customer order composed of one or more OrderItems.

    Encapsulates the invariant that an order must contain at least one
    item and exposes a computed total based on its items.
    """

    def __init__(self, order_id: str, customer_id: str, items, status: str = OrderStatus.PENDING):
        if not items:
            raise InvalidOrderError("Order must contain at least one item")
        OrderStatus.validate(status)
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = list(items)
        self.status = status

    def total(self) -> Money:
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def confirm(self) -> None:
        self.status = OrderStatus.CONFIRMED

    def reject(self) -> None:
        self.status = OrderStatus.REJECTED
from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderError


class Product:
    """Domain entity representing a sellable product and its current stock level."""

    def __init__(self, product_id, name, price: Money, stock_quantity: int):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock_quantity = stock_quantity

    def has_sufficient_stock(self, quantity):
        return self.stock_quantity >= quantity

    def decrease_stock(self, quantity):
        if quantity > self.stock_quantity:
            raise ValueError("Cannot decrease stock below zero")
        self.stock_quantity -= quantity


class Customer:
    """Domain entity representing a customer capable of placing orders."""

    def __init__(self, customer_id, name, email):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Domain entity representing a single line item within an order."""

    def __init__(self, product_id, quantity, unit_price: Money):
        if quantity <= 0:
            raise InvalidOrderError("Order item quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self):
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order composed of order items."""

    def __init__(self, order_id, customer_id, items):
        if not items:
            raise InvalidOrderError("An order must contain at least one item")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING
        self.total = self._calculate_total()

    def _calculate_total(self):
        total = Money(0)
        for item in self.items:
            total = total.add(item.line_total())
        return total

    def confirm(self):
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderError("Only pending orders can be confirmed")
        self.status = OrderStatus.CONFIRMED

    def cancel(self):
        if self.status == OrderStatus.CONFIRMED:
            raise InvalidOrderError("Confirmed orders cannot be cancelled")
        self.status = OrderStatus.CANCELLED
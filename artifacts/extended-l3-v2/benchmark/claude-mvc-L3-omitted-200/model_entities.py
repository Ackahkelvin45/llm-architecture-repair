"""Domain entity definitions for the order placement feature."""


class User:
    """Represents a registered user of the system."""

    def __init__(self, user_id, username, email):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r})"


class Product:
    """Represents a sellable product with price and stock information."""

    def __init__(self, product_id, name, price, stock):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def has_sufficient_stock(self, quantity):
        return self.stock >= quantity

    def reduce_stock(self, quantity):
        if not self.has_sufficient_stock(quantity):
            raise ValueError(f"Insufficient stock for product {self.product_id}")
        self.stock -= quantity

    def __repr__(self):
        return f"Product(id={self.product_id}, name={self.name!r}, stock={self.stock})"


class OrderItem:
    """A single line item within an order: a product and its quantity."""

    def __init__(self, product_id, quantity, unit_price):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self):
        return self.quantity * self.unit_price

    def __repr__(self):
        return f"OrderItem(product_id={self.product_id}, qty={self.quantity})"


class Order:
    """An aggregate representing a customer order and its items."""

    def __init__(self, order_id, user_id, items, status):
        self.order_id = order_id
        self.user_id = user_id
        self.items = items
        self.status = status

    def total(self):
        return sum(item.subtotal() for item in self.items)

    def __repr__(self):
        return (f"Order(id={self.order_id}, user_id={self.user_id}, "
                f"status={self.status}, total={self.total()})")
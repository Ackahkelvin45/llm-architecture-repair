"""Plain domain entities that make up the Model layer of the application."""


class User:
    """Represents a registered customer able to place orders."""

    def __init__(self, user_id, name, email, balance=0.0):
        self.id = user_id
        self.name = name
        self.email = email
        self.balance = float(balance)

    def __repr__(self):
        return f"User(id={self.id}, name={self.name!r}, balance={self.balance})"


class Product:
    """Represents an item in the catalog that can be purchased."""

    def __init__(self, product_id, name, price, stock):
        self.id = product_id
        self.name = name
        self.price = float(price)
        self.stock = int(stock)

    def __repr__(self):
        return f"Product(id={self.id}, name={self.name!r}, stock={self.stock})"


class OrderItem:
    """A single line item inside an order: a product, quantity and price snapshot."""

    def __init__(self, product_id, quantity, unit_price):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = float(unit_price)

    def subtotal(self):
        return self.unit_price * self.quantity


class Order:
    """An aggregate representing a placed order and its line items."""

    def __init__(self, order_id, user_id, items):
        self.id = order_id
        self.user_id = user_id
        self.items = items
        self.status = "PENDING"

    def total(self):
        return sum(item.subtotal() for item in self.items)
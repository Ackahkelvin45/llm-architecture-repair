"""Domain entities for the order placement feature."""


class User:
    """Represents a registered user in the system."""

    def __init__(self, user_id, username, email):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username})"


class Product:
    """Represents a purchasable product with stock tracking."""

    def __init__(self, product_id, name, price, stock):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def reserve_stock(self, quantity):
        if quantity > self.stock:
            raise ValueError("Not enough stock")
        self.stock -= quantity


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product, quantity):
        self.product = product
        self.quantity = quantity

    @property
    def subtotal(self):
        return self.product.price * self.quantity


class Order:
    """Represents a placed order composed of order items belonging to a user."""

    def __init__(self, order_id, user, items):
        self.order_id = order_id
        self.user = user
        self.items = items
        self.status = "PENDING"

    @property
    def total(self):
        return sum(item.subtotal for item in self.items)

    def confirm(self):
        self.status = "CONFIRMED"
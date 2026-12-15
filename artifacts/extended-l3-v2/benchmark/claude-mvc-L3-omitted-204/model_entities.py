"""Domain entity definitions for the order placement feature."""


class User:
    """Represents a registered user with a wallet balance."""

    def __init__(self, user_id, username, email, balance=0.0):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.balance = balance

    def deduct_balance(self, amount):
        """Deduct an amount from the user's balance."""
        self.balance -= amount

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, balance={self.balance})"


class Product:
    """Represents a purchasable product with stock tracking."""

    def __init__(self, product_id, name, price, stock):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def reduce_stock(self, quantity):
        """Reduce stock by the given quantity."""
        self.stock -= quantity

    def __repr__(self):
        return f"Product(id={self.product_id}, name={self.name}, price={self.price}, stock={self.stock})"


class OrderItem:
    """A single line item inside an order."""

    def __init__(self, product_id, quantity, unit_price):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self):
        """Return the subtotal for this line item."""
        return self.quantity * self.unit_price

    def __repr__(self):
        return f"OrderItem(product_id={self.product_id}, qty={self.quantity}, price={self.unit_price})"


class Order:
    """Aggregates order items for a given user and tracks status."""

    STATUS_PENDING = "PENDING"
    STATUS_CONFIRMED = "CONFIRMED"

    def __init__(self, order_id, user_id, items):
        self.order_id = order_id
        self.user_id = user_id
        self.items = items
        self.status = Order.STATUS_PENDING

    @property
    def total(self):
        """Return the total cost of the order."""
        return sum(item.subtotal for item in self.items)

    def confirm(self):
        """Mark the order as confirmed."""
        self.status = Order.STATUS_CONFIRMED

    def __repr__(self):
        return f"Order(id={self.order_id}, user_id={self.user_id}, total={self.total}, status={self.status})"
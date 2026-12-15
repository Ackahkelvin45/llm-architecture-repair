class Money:
    """Value object representing a monetary amount in a given currency."""

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise ValueError("Amount cannot be negative")
        self.amount = amount
        self.currency = currency

    def add(self, other):
        if self.currency != other.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor):
        return Money(self.amount * factor, self.currency)


class OrderItem:
    """Represents a single purchasable line item within an order."""

    def __init__(self, product_id, quantity, unit_price):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self):
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its lifecycle state."""

    def __init__(self, order_id, customer_id, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = "PENDING"

    def total(self):
        if not self.items:
            return Money(0)
        running_total = Money(0, self.items[0].unit_price.currency)
        for item in self.items:
            running_total = running_total.add(item.line_total())
        return running_total

    def mark_paid(self):
        self.status = "PAID"
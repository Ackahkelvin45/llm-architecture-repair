"""Domain entities for the order placement feature (core layer)."""


class OrderStatus:
    """Represents the finite set of lifecycle states an order may occupy."""

    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"


class OrderItem:
    """Value object describing a single product line within an order.

    properties: immutable
    """

    def __init__(self, product_id, quantity, unit_price):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price cannot be negative")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self):
        return self.quantity * self.unit_price


class Order:
    """Aggregate root representing a customer's order and its state."""

    def __init__(self, order_id, customer_id, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def total_amount(self):
        return sum(item.subtotal() for item in self.items)

    def mark_paid(self):
        self.status = OrderStatus.PAID

    def mark_failed(self):
        self.status = OrderStatus.FAILED
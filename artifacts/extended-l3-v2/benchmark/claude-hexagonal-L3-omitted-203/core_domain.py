from datetime import datetime


class OrderStatus:
    """Enumeration-like container for the possible states of an Order."""
    PENDING = "PENDING"
    PAID = "PAID"
    CONFIRMED = "CONFIRMED"
    FAILED = "FAILED"


class OrderItem:
    """A single line item within an order, holding product and quantity info."""

    def __init__(self, product_id, unit_price, quantity):
        self.product_id = product_id
        self.unit_price = unit_price
        self.quantity = quantity

    def subtotal(self):
        return self.unit_price * self.quantity

    def __repr__(self):
        return f"<OrderItem {self.product_id} x{self.quantity}>"


class Order:
    """Aggregate root representing a customer order and its lifecycle."""

    def __init__(self, order_id, customer_id, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING
        self.created_at = datetime.utcnow()

    def total_amount(self):
        return sum(item.subtotal() for item in self.items)

    def mark_paid(self):
        self.status = OrderStatus.PAID

    def mark_confirmed(self):
        self.status = OrderStatus.CONFIRMED

    def mark_failed(self):
        self.status = OrderStatus.FAILED

    def __repr__(self):
        return f"<Order {self.order_id} status={self.status} total={self.total_amount()}>"
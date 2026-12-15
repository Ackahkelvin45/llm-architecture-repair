"""Domain layer: core business entities for the order placement feature."""


class OrderItem:
    """Represents a single line item that belongs to an order.

    properties: value_object
    """

    def __init__(self, product_id, quantity, unit_price):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self):
        return self.quantity * self.unit_price


class Order:
    """Aggregate root representing a customer order and its lifecycle.

    properties: entity
    """

    def __init__(self, order_id, customer_id, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = "CREATED"

    def total(self):
        return sum(item.subtotal() for item in self.items)

    def mark_paid(self):
        self.status = "PAID"

    def mark_failed(self):
        self.status = "FAILED"
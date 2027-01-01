"""Domain layer: pure business entities and value objects.

This module has no knowledge of ports or adapters. It only models the
concepts of the order-placement feature.
"""


class OrderItem:
    """A single line item belonging to an order."""

    def __init__(self, product_id: str, unit_price: float, quantity: int):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price cannot be negative")
        self.product_id = product_id
        self.unit_price = unit_price
        self.quantity = quantity

    @property
    def subtotal(self) -> float:
        return self.unit_price * self.quantity


class Order:
    """Aggregate root representing a customer order."""

    def __init__(self, order_id: str, customer_id: str, items: list):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = "CREATED"

    @property
    def total(self) -> float:
        return sum(item.subtotal for item in self.items)

    def mark_paid(self):
        self.status = "PAID"

    def mark_failed(self):
        self.status = "FAILED"


class InsufficientStockError(Exception):
    """Raised when the business rules detect a stock shortage."""


class PaymentDeclinedError(Exception):
    """Raised when the payment gateway declines a charge."""
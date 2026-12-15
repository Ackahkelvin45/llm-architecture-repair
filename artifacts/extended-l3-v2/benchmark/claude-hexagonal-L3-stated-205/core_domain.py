"""Domain module for the order placement feature (core layer).

Contains the core domain entities and value objects. This module must not
import anything from the adapters layer.
"""

from typing import List


class Money:
    """Value object representing a monetary amount in a single currency.

    properties: immutable
    """

    def __init__(self, amount: float, currency: str = "USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = round(float(amount), 2)
        self._currency = currency

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    def add(self, other: "Money") -> "Money":
        if other.currency != self._currency:
            raise ValueError("Cannot add money of different currencies")
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor: float) -> "Money":
        return Money(self._amount * factor, self._currency)

    def __repr__(self) -> str:
        return f"Money({self._amount}, {self._currency})"


class OrderItem:
    """A single line item within an order.

    Encapsulates a product, its quantity and unit price.
    """

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """The Order aggregate root.

    Tracks the items, customer and status of a placed order.
    """

    STATUS_NEW = "NEW"
    STATUS_PLACED = "PLACED"

    def __init__(self, order_id: str, customer_id: str, items: List[OrderItem]):
        if not items:
            raise ValueError("An order must contain at least one item")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = Order.STATUS_NEW

    def total_amount(self) -> Money:
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_placed(self) -> None:
        self.status = Order.STATUS_PLACED

    def __repr__(self) -> str:
        return f"Order({self.order_id}, {self.customer_id}, {self.status})"
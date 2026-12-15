from decimal import Decimal
from typing import List

from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderStateError


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Customer:
    """Represents a customer placing orders."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class Order:
    """Aggregate root encapsulating order state, invariants and lifecycle transitions."""

    def __init__(self, order_id: str, customer_id: str, items: List[OrderItem]):
        if not items:
            raise ValueError("Order must contain at least one item")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.CREATED

    def total(self) -> Money:
        currency = self.items[0].unit_price.currency
        total = Money(Decimal("0"), currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_as_paid(self) -> None:
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError(f"Cannot pay order in status {self.status}")
        self.status = OrderStatus.PAID

    def cancel(self) -> None:
        if self.status == OrderStatus.SHIPPED:
            raise InvalidOrderStateError("Cannot cancel a shipped order")
        self.status = OrderStatus.CANCELLED

    def ship(self) -> None:
        if self.status != OrderStatus.PAID:
            raise InvalidOrderStateError("Only paid orders can be shipped")
        self.status = OrderStatus.SHIPPED
"""Domain entities and aggregates for the order placement feature."""
from datetime import datetime, timezone
from typing import List

from domain_value_objects import Money, OrderStatus
from domain_exceptions import (
    EmptyOrderError,
    InvalidOrderStateError,
    InvalidOrderItemError,
)


class Customer:
    """Represents a customer who can place orders."""

    def __init__(self, customer_id: str, name: str, email: str):
        if not name.strip():
            raise ValueError("Customer name cannot be blank")
        self.customer_id = customer_id
        self.name = name
        self.email = email

    def __repr__(self):
        return f"Customer(id={self.customer_id!r}, name={self.name!r})"


class OrderItem:
    """A single line item within an order, tying a product to a quantity and price."""

    def __init__(self, product_id: str, name: str, unit_price: Money, quantity: int):
        if quantity <= 0:
            raise InvalidOrderItemError("Order item quantity must be positive")
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)

    def __repr__(self):
        return f"OrderItem(product_id={self.product_id!r}, qty={self.quantity})"


class Order:
    """Aggregate root encapsulating an order's items, status and invariants."""

    def __init__(self, order_id: str, customer: Customer, currency: str = "USD"):
        self.order_id = order_id
        self.customer = customer
        self.currency = currency
        self.items: List[OrderItem] = []
        self.status = OrderStatus.PENDING
        self.created_at = datetime.now(timezone.utc)

    def add_item(self, item: OrderItem) -> None:
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Cannot add items to a non-pending order")
        if item.unit_price.currency != self.currency:
            raise InvalidOrderItemError("Item currency mismatch with order currency")
        self.items.append(item)

    def total(self) -> Money:
        result = Money(0, self.currency)
        for item in self.items:
            result = result.add(item.subtotal())
        return result

    def confirm(self) -> None:
        if not self.items:
            raise EmptyOrderError("Cannot confirm an order with no items")
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Only pending orders can be confirmed")
        self.status = OrderStatus.CONFIRMED

    def cancel(self) -> None:
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderStateError("Order is already cancelled")
        self.status = OrderStatus.CANCELLED

    def __repr__(self):
        return f"Order(id={self.order_id!r}, status={self.status.value}, items={len(self.items)})"
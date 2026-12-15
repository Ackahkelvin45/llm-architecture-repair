"""Core domain entities and aggregates for the order placement feature."""

from enum import Enum
from typing import List

from domain_value_objects import Money, Address
from domain_exceptions import InvalidOrderStateError, InsufficientStockError


class OrderStatus(Enum):
    """Enumerates the possible lifecycle states of an order."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class Product:
    """Represents a purchasable product with a price and available stock."""

    def __init__(self, product_id: str, name: str, price: Money, stock: int):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def reserve(self, quantity: int) -> None:
        """Decrease available stock, enforcing that enough stock exists."""
        if quantity <= 0:
            raise ValueError("Quantity must be positive.")
        if quantity > self.stock:
            raise InsufficientStockError(
                f"Insufficient stock for product '{self.product_id}': "
                f"requested {quantity}, available {self.stock}."
            )
        self.stock -= quantity


class Customer:
    """Represents a customer capable of placing orders."""

    def __init__(self, customer_id: str, name: str, address: Address):
        self.customer_id = customer_id
        self.name = name
        self.address = address


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and enforcing its lifecycle rules."""

    def __init__(self, order_id: str, customer_id: str, items: List[OrderItem]):
        if not items:
            raise ValueError("An order must contain at least one item.")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def total(self) -> Money:
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def confirm(self) -> None:
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError(
                f"Cannot confirm order '{self.order_id}' in state {self.status.value}."
            )
        self.status = OrderStatus.CONFIRMED

    def cancel(self) -> None:
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderStateError(
                f"Order '{self.order_id}' is already cancelled."
            )
        self.status = OrderStatus.CANCELLED
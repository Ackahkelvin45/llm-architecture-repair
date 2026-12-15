"""Core domain module containing entities, value objects and repository port."""

from abc import ABC, abstractmethod
from typing import List, Optional


class Money:
    """
    Value object representing a monetary amount in a given currency.
    """

    def __init__(self, amount: float, currency: str = "USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self.amount = round(float(amount), 2)
        self.currency = currency

    def add(self, other: "Money") -> "Money":
        if other.currency != self.currency:
            raise ValueError("Cannot add Money of different currencies")
        return Money(self.amount + other.amount, self.currency)

    def __repr__(self) -> str:
        return f"Money({self.amount} {self.currency})"


class OrderStatus:
    """
    Simple constant holder describing the possible lifecycle states of an order.
    """
    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


class OrderItem:
    """
    Entity representing a single line item within an order.
    """

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return Money(self.unit_price.amount * self.quantity, self.unit_price.currency)


class Order:
    """
    Aggregate root entity representing a customer order.

    properties: entity
    """

    def __init__(self, order_id: str, customer_id: str, items: List[OrderItem]):
        if not items:
            raise ValueError("Order must contain at least one item")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def total(self) -> Money:
        currency = self.items[0].unit_price.currency
        running = Money(0, currency)
        for item in self.items:
            running = running.add(item.subtotal())
        return running

    def mark_paid(self) -> None:
        self.status = OrderStatus.PAID

    def mark_cancelled(self) -> None:
        self.status = OrderStatus.CANCELLED


class OrderRepository(ABC):
    """
    Core-defined repository interface (port) that persistence adapters must implement.
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List[Order]:
        raise NotImplementedError
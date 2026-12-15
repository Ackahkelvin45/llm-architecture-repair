"""Value objects for the order domain."""
from enum import Enum


class OrderStatus(Enum):
    """Represents the lifecycle status of an Order."""
    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


class Money:
    """Immutable value object representing a monetary amount."""

    __slots__ = ("_amount",)

    def __init__(self, amount):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = round(float(amount), 2)

    @property
    def amount(self):
        return self._amount

    def add(self, other):
        return Money(self._amount + other.amount)

    def multiply(self, factor):
        return Money(self._amount * factor)

    def __eq__(self, other):
        return isinstance(other, Money) and self._amount == other._amount

    def __repr__(self):
        return f"Money({self._amount:.2f})"
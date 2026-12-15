"""Value objects shared across the order placement domain model."""

from enum import Enum


class OrderStatus(Enum):
    """Enumerates the lifecycle states of an Order."""
    PENDING = "PENDING"
    PLACED = "PLACED"
    CANCELLED = "CANCELLED"


class Money:
    """Immutable value object representing a monetary amount in a currency."""

    __slots__ = ("amount", "currency")

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self.amount = round(float(amount), 2)
        self.currency = currency

    def add(self, other):
        """Returns a new Money instance representing the sum of two amounts."""
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor):
        """Returns a new Money instance representing this amount multiplied by a factor."""
        return Money(self.amount * factor, self.currency)

    def _check_currency(self, other):
        if self.currency != other.currency:
            raise ValueError("Cannot operate on Money with different currencies")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self.amount == other.amount
            and self.currency == other.currency
        )

    def __repr__(self):
        return f"Money({self.amount}, {self.currency})"
from enum import Enum


class OrderStatus(Enum):
    """Represents the lifecycle status of an Order."""
    PENDING = "PENDING"
    PLACED = "PLACED"
    CANCELLED = "CANCELLED"


class Money:
    """Immutable value object representing a monetary amount in a given currency."""

    __slots__ = ("_amount", "_currency")

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = round(float(amount), 2)
        self._currency = currency

    @property
    def amount(self):
        return self._amount

    @property
    def currency(self):
        return self._currency

    def add(self, other):
        if other.currency != self._currency:
            raise ValueError("Cannot add Money of different currencies")
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor):
        return Money(self._amount * factor, self._currency)

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other.amount
            and self._currency == other.currency
        )

    def __repr__(self):
        return f"Money({self._amount}, {self._currency})"
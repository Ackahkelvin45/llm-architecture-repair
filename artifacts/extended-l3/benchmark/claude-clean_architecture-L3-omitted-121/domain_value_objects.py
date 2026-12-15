from enum import Enum


class OrderStatus(Enum):
    """Enumerates the possible lifecycle states of an Order."""
    CREATED = "CREATED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"
    SHIPPED = "SHIPPED"


class Money:
    """Represents an immutable monetary amount in a specific currency."""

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
        self._check_currency(other)
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor):
        return Money(self._amount * factor, self._currency)

    def _check_currency(self, other):
        if self._currency != other.currency:
            raise ValueError("Currency mismatch")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other.amount
            and self._currency == other.currency
        )

    def __repr__(self):
        return f"Money({self._amount}, {self._currency})"
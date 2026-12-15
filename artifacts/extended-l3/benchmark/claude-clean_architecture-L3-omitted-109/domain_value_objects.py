from decimal import Decimal, ROUND_HALF_UP
from enum import Enum


class Money:
    """Value object representing a monetary amount in a specific currency."""

    def __init__(self, amount, currency="USD"):
        decimal_amount = Decimal(str(amount)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        if decimal_amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = decimal_amount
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
        return Money(self._amount * Decimal(str(factor)), self._currency)

    def _check_currency(self, other):
        if self._currency != other.currency:
            raise ValueError("Currency mismatch between Money instances")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other.amount
            and self._currency == other.currency
        )

    def __repr__(self):
        return f"Money({self._amount} {self._currency})"


class OrderStatus(Enum):
    """Enumeration of possible order lifecycle states."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
"""Domain value objects: immutable primitives with no identity of their own."""

from decimal import Decimal
from enum import Enum


class Money:
    """Represents an immutable monetary amount in a given currency."""

    def __init__(self, amount: Decimal, currency: str = "USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = Decimal(amount)
        self._currency = currency

    @property
    def amount(self) -> Decimal:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    def add(self, other: "Money") -> "Money":
        self._assert_same_currency(other)
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor: int) -> "Money":
        return Money(self._amount * factor, self._currency)

    def _assert_same_currency(self, other: "Money") -> None:
        if other.currency != self._currency:
            raise ValueError("Cannot operate on Money with different currencies")

    def __eq__(self, other) -> bool:
        return isinstance(other, Money) and self._amount == other.amount and self._currency == other.currency

    def __repr__(self) -> str:
        return f"Money({self._amount} {self._currency})"


class OrderStatus(Enum):
    """Enumerates the lifecycle states an Order can be in."""

    PENDING = "PENDING"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    CANCELLED = "CANCELLED"
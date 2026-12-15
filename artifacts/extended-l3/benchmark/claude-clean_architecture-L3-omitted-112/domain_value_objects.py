"""Domain value objects: immutable, self-validating primitives."""
from decimal import Decimal, InvalidOperation
from enum import Enum


class Money:
    """Represents a monetary amount tied to a currency. Immutable value object."""

    __slots__ = ("_amount", "_currency")

    def __init__(self, amount, currency: str = "USD"):
        try:
            normalized = Decimal(str(amount))
        except InvalidOperation:
            raise ValueError(f"Invalid monetary amount: {amount!r}")
        if normalized < 0:
            raise ValueError("Money amount cannot be negative")
        object.__setattr__(self, "_amount", normalized)
        object.__setattr__(self, "_currency", currency)

    @property
    def amount(self) -> Decimal:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    def add(self, other: "Money") -> "Money":
        self._assert_same_currency(other)
        return Money(self._amount + other._amount, self._currency)

    def multiply(self, factor: int) -> "Money":
        return Money(self._amount * Decimal(factor), self._currency)

    def _assert_same_currency(self, other: "Money") -> None:
        if self._currency != other._currency:
            raise ValueError("Cannot operate on Money with different currencies")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other._amount
            and self._currency == other._currency
        )

    def __repr__(self):
        return f"Money({self._amount}, {self._currency!r})"


class OrderStatus(Enum):
    """Enumerates the lifecycle states of an Order aggregate."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
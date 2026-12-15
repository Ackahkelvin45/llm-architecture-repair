"""Value objects for the ordering domain."""

from enum import Enum


class OrderStatus(Enum):
    """Enumerates the lifecycle states of an Order."""
    CREATED = "CREATED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


class Money:
    """Immutable value object representing a monetary amount in a given currency."""

    def __init__(self, amount: float, currency: str = "USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = round(float(amount), 2)
        self._currency = currency

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    def add(self, other: "Money") -> "Money":
        """Return a new Money instance representing the sum of two amounts."""
        self._assert_same_currency(other)
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor: int) -> "Money":
        """Return a new Money instance scaled by an integer factor."""
        return Money(self._amount * factor, self._currency)

    def _assert_same_currency(self, other: "Money") -> None:
        if self._currency != other.currency:
            raise ValueError("Cannot operate on Money with different currencies")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other.amount
            and self._currency == other.currency
        )

    def __repr__(self):
        return f"Money({self._amount}, {self._currency})"
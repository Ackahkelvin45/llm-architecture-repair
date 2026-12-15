from enum import Enum
from decimal import Decimal


class Money:
    """Value object representing a monetary amount in a specific currency."""

    def __init__(self, amount: Decimal, currency: str = "USD"):
        amount = Decimal(amount)
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = amount
        self._currency = currency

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
        return Money(self._amount * factor, self._currency)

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
        return f"Money({self._amount} {self._currency})"


class OrderStatus(Enum):
    """Enumeration of the possible lifecycle states of an Order."""

    CREATED = "CREATED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"
    SHIPPED = "SHIPPED"
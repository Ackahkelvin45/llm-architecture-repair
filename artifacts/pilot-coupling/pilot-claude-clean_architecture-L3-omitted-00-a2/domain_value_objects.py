from enum import Enum


class OrderStatus(Enum):
    """Enumerates the possible lifecycle states of an Order."""
    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


class Money:
    """Value object representing an immutable monetary amount in a specific currency."""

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
        self._check_currency(other)
        return Money(self._amount + other._amount, self._currency)

    def multiply(self, factor: int) -> "Money":
        if factor < 0:
            raise ValueError("Factor cannot be negative")
        return Money(self._amount * factor, self._currency)

    def _check_currency(self, other: "Money") -> None:
        if self._currency != other._currency:
            raise ValueError("Currency mismatch between Money instances")

    def __eq__(self, other) -> bool:
        return (
            isinstance(other, Money)
            and self._amount == other._amount
            and self._currency == other._currency
        )

    def __repr__(self) -> str:
        return f"Money({self._amount}, {self._currency!r})"
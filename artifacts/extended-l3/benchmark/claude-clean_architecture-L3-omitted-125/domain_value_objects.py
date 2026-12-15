"""Domain value objects: immutable objects with no identity of their own."""
from dataclasses import dataclass
from enum import Enum


class OrderStatus(Enum):
    """Enumerates the lifecycle states of an Order."""
    CREATED = "CREATED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"
    SHIPPED = "SHIPPED"


@dataclass(frozen=True)
class Money:
    """Represents an immutable monetary amount in a given currency.

    Amounts are stored as integers in the smallest currency unit
    (e.g. cents) to avoid floating point rounding issues.
    """
    amount: int
    currency: str = "USD"

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Money amount cannot be negative")

    def add(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor: int) -> "Money":
        if factor < 0:
            raise ValueError("Factor cannot be negative")
        return Money(self.amount * factor, self.currency)

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError("Currency mismatch between Money instances")

    def __str__(self) -> str:
        return f"{self.amount / 100:.2f} {self.currency}"
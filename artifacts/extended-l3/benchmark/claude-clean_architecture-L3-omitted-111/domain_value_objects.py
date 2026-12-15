from enum import Enum
from dataclasses import dataclass


class OrderStatus(Enum):
    """Enumerates the possible lifecycle states of an Order."""
    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class Money:
    """Immutable value object representing a monetary amount in a given currency."""
    amount: float
    currency: str = "USD"

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Money amount cannot be negative")

    def add(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor: float) -> "Money":
        return Money(self.amount * factor, self.currency)

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError("Currency mismatch between Money instances")

    def __str__(self) -> str:
        return f"{self.amount:.2f} {self.currency}"
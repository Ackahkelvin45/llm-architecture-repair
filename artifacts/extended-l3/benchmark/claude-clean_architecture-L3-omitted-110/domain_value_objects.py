from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class Money:
    """Represents an immutable monetary amount expressed in a single currency."""

    amount: float
    currency: str = "USD"

    def add(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Cannot add Money values with different currencies")
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor: float) -> "Money":
        return Money(self.amount * factor, self.currency)

    def __str__(self) -> str:
        return f"{self.amount:.2f} {self.currency}"


class OrderStatus(Enum):
    """Enumerates the lifecycle states an Order aggregate can be in."""

    PENDING = "PENDING"
    PLACED = "PLACED"
    CANCELLED = "CANCELLED"
"""Domain layer: immutable value objects used by the order aggregate."""
from __future__ import annotations

from dataclasses import dataclass

from infrastructure_exceptions import ValidationError


@dataclass(frozen=True)
class Money:
    """A non-negative monetary amount rounded to two decimal places."""

    amount: float

    def __post_init__(self) -> None:
        """Reject negative monetary amounts at construction time."""
        if self.amount < 0:
            raise ValidationError("money amount cannot be negative")

    def multiply(self, factor: int) -> "Money":
        """Return a new Money scaled by an integer factor."""
        return Money(round(self.amount * factor, 2))


@dataclass(frozen=True)
class Quantity:
    """A positive whole-number quantity of items."""

    value: int

    def __post_init__(self) -> None:
        """Reject non-positive quantities at construction time."""
        if self.value <= 0:
            raise ValidationError("quantity must be greater than zero")
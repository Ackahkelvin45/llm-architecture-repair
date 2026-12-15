"""Value objects shared across the domain layer."""


class Money:
    """Represents an immutable monetary amount expressed in integer cents."""

    def __init__(self, cents: int):
        if cents < 0:
            raise ValueError("Money cannot be negative")
        self._cents = cents

    @property
    def cents(self) -> int:
        return self._cents

    def add(self, other: "Money") -> "Money":
        return Money(self._cents + other.cents)

    def multiply(self, factor: int) -> "Money":
        return Money(self._cents * factor)

    def __eq__(self, other):
        return isinstance(other, Money) and self._cents == other.cents

    def __repr__(self):
        return f"Money({self._cents})"


class OrderStatus:
    """Enumerates the lifecycle states an order can occupy."""

    PENDING = "PENDING"
    PLACED = "PLACED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"
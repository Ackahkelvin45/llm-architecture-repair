from enum import Enum


class Money:
    """Value object representing a monetary amount in a single currency."""
    __slots__ = ("_amount",)

    def __init__(self, amount):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = round(float(amount), 2)

    @property
    def amount(self):
        return self._amount

    def add(self, other):
        return Money(self._amount + other._amount)

    def multiply(self, factor):
        if factor < 0:
            raise ValueError("factor cannot be negative")
        return Money(self._amount * factor)

    def __eq__(self, other):
        return isinstance(other, Money) and self._amount == other._amount

    def __repr__(self):
        return f"Money({self._amount:.2f})"


class OrderStatus(Enum):
    """Enumeration of the lifecycle states an Order can be in."""
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
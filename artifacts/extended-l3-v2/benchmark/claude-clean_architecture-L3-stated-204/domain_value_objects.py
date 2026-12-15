"""Domain value objects module."""


class Money:
    """Immutable value object representing a monetary amount in a currency."""

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self.amount = amount
        self.currency = currency

    def add(self, other):
        if other.currency != self.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor):
        return Money(self.amount * factor, self.currency)

    def __repr__(self):
        return f"Money({self.amount}, {self.currency})"
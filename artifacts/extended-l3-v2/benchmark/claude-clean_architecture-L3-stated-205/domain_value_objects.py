class Money:
    """Value object representing an immutable monetary amount in a given currency."""

    __slots__ = ("amount", "currency")

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise ValueError("Amount cannot be negative")
        self.amount = amount
        self.currency = currency

    def add(self, other):
        if self.currency != other.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount + other.amount, self.currency)

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self.amount == other.amount
            and self.currency == other.currency
        )

    def __repr__(self):
        return f"Money({self.amount} {self.currency})"


class OrderStatus:
    """Enumeration-like class listing the valid lifecycle states of an Order."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
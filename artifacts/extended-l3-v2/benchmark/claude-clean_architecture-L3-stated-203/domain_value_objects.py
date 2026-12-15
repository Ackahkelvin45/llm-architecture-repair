"""Domain value objects for the order placement feature."""


class Money:
    """Represents an immutable monetary amount with basic arithmetic operations."""

    def __init__(self, amount: float, currency: str = "USD"):
        if amount < 0:
            raise ValueError("Amount cannot be negative")
        self._amount = round(amount, 2)
        self._currency = currency

    @property
    def amount(self):
        return self._amount

    @property
    def currency(self):
        return self._currency

    def add(self, other: "Money") -> "Money":
        if other.currency != self._currency:
            raise ValueError("Currency mismatch")
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor: float) -> "Money":
        return Money(self._amount * factor, self._currency)

    def __repr__(self):
        return f"Money({self._amount} {self._currency})"


class OrderStatus:
    """Enumerates the possible lifecycle states of an order."""

    CREATED = "CREATED"
    PAID = "PAID"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
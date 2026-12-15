class Money:
    """Value object representing an amount of money in a single currency."""

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = round(float(amount), 2)
        self._currency = currency

    @property
    def amount(self):
        return self._amount

    @property
    def currency(self):
        return self._currency

    def add(self, other):
        self._check_currency(other)
        return Money(self._amount + other._amount, self._currency)

    def multiply(self, factor):
        return Money(self._amount * factor, self._currency)

    def _check_currency(self, other):
        if self._currency != other._currency:
            raise ValueError("Currency mismatch")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other._amount
            and self._currency == other._currency
        )

    def __repr__(self):
        return f"Money({self._amount}, {self._currency})"


class OrderStatus:
    """Enumeration-like class describing the lifecycle states of an order."""

    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"
    SHIPPED = "SHIPPED"

    _VALID = {PENDING, PAID, CANCELLED, SHIPPED}

    @classmethod
    def is_valid(cls, status):
        return status in cls._VALID
class Money:
    """Value object representing a monetary amount with an associated currency."""

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise ValueError("Amount cannot be negative")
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
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor):
        return Money(self._amount * factor, self._currency)

    def _check_currency(self, other):
        if self._currency != other.currency:
            raise ValueError("Currency mismatch between money values")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other.amount
            and self._currency == other.currency
        )

    def __repr__(self):
        return f"Money({self._amount}, {self._currency})"


class OrderStatus:
    """Represents the lifecycle status of an order and the valid transitions between them."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"

    _TRANSITIONS = {
        PENDING: {CONFIRMED, CANCELLED},
        CONFIRMED: {CANCELLED},
        CANCELLED: set(),
    }

    @classmethod
    def can_transition(cls, current, target):
        return target in cls._TRANSITIONS.get(current, set())
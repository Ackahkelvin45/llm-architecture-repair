"""Value objects for the domain layer.

Value objects are immutable and compared by value, not identity.
"""

from decimal import Decimal


class Money:
    """Represents a monetary amount in a specific currency.

    Immutable value object providing basic arithmetic while guarding
    against mixing currencies.
    """

    __slots__ = ("_amount", "_currency")

    def __init__(self, amount, currency="USD"):
        if not isinstance(amount, (int, float, Decimal, str)):
            raise TypeError("amount must be numeric")
        self._amount = Decimal(str(amount))
        self._currency = currency

    @property
    def amount(self):
        return self._amount

    @property
    def currency(self):
        return self._currency

    def add(self, other):
        self._assert_same_currency(other)
        return Money(self._amount + other._amount, self._currency)

    def multiply(self, factor):
        return Money(self._amount * Decimal(str(factor)), self._currency)

    def is_greater_than(self, other):
        self._assert_same_currency(other)
        return self._amount > other._amount

    def _assert_same_currency(self, other):
        if self._currency != other._currency:
            raise ValueError("Cannot operate on Money with different currencies")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other._amount
            and self._currency == other._currency
        )

    def __repr__(self):
        return f"Money({self._amount}, {self._currency})"


class OrderStatus:
    """Enumerates valid states an Order can be in.

    Implemented as a simple class of constants plus a validation helper
    to avoid depending on external enum libraries (though stdlib enum
    would also be fine, this keeps behaviour explicit).
    """

    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"

    _VALID = {PENDING, PAID, CANCELLED}

    @classmethod
    def validate(cls, status):
        if status not in cls._VALID:
            raise ValueError(f"Invalid order status: {status}")
        return status
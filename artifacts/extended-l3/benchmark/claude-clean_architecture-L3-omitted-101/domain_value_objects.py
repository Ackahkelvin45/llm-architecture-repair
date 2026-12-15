"""Value objects used across the domain layer (Money, OrderStatus)."""


class Money:
    """Represents an immutable monetary amount in a given currency.

    Amounts are stored internally as integer cents to avoid floating
    point rounding errors.
    """

    def __init__(self, amount_cents: int, currency: str = "USD"):
        if amount_cents < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount_cents = amount_cents
        self._currency = currency

    @property
    def amount_cents(self) -> int:
        return self._amount_cents

    @property
    def currency(self) -> str:
        return self._currency

    def add(self, other: "Money") -> "Money":
        self._assert_same_currency(other)
        return Money(self._amount_cents + other.amount_cents, self._currency)

    def multiply(self, factor: int) -> "Money":
        return Money(self._amount_cents * factor, self._currency)

    def _assert_same_currency(self, other: "Money") -> None:
        if other.currency != self._currency:
            raise ValueError("Cannot operate on Money with different currencies")

    def __eq__(self, other) -> bool:
        return (
            isinstance(other, Money)
            and other.amount_cents == self._amount_cents
            and other.currency == self._currency
        )

    def __repr__(self) -> str:
        return f"Money({self._amount_cents}, '{self._currency}')"


class OrderStatus:
    """Represents the finite set of valid states an Order can be in."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"

    _VALID_STATES = {PENDING, CONFIRMED, REJECTED}

    @classmethod
    def validate(cls, status: str) -> None:
        if status not in cls._VALID_STATES:
            raise ValueError(f"Invalid order status: {status}")
"""Immutable value objects used throughout the domain layer."""


class Money:
    """Represents a monetary amount in a specific currency.

    Value object: equality is based on value, instances are immutable and
    arithmetic operations return new instances instead of mutating state.
    """

    __slots__ = ("_amount_cents", "_currency")

    def __init__(self, amount_cents: int, currency: str = "USD"):
        if amount_cents < 0:
            raise ValueError("Money amount cannot be negative")
        if not currency or len(currency) != 3:
            raise ValueError("Currency must be a 3-letter code")
        self._amount_cents = amount_cents
        self._currency = currency.upper()

    @property
    def amount_cents(self) -> int:
        return self._amount_cents

    @property
    def currency(self) -> str:
        return self._currency

    def add(self, other: "Money") -> "Money":
        self._assert_same_currency(other)
        return Money(self._amount_cents + other._amount_cents, self._currency)

    def multiply(self, factor: int) -> "Money":
        if factor < 0:
            raise ValueError("Cannot multiply Money by a negative factor")
        return Money(self._amount_cents * factor, self._currency)

    def _assert_same_currency(self, other: "Money") -> None:
        if self._currency != other._currency:
            raise ValueError("Cannot operate on Money with different currencies")

    def __eq__(self, other) -> bool:
        return (
            isinstance(other, Money)
            and self._amount_cents == other._amount_cents
            and self._currency == other._currency
        )

    def __repr__(self) -> str:
        return f"Money({self._amount_cents}, '{self._currency}')"

    def __str__(self) -> str:
        return f"{self._amount_cents / 100:.2f} {self._currency}"


class Address:
    """Represents an immutable shipping address value object."""

    __slots__ = ("street", "city", "postal_code", "country")

    def __init__(self, street: str, city: str, postal_code: str, country: str):
        if not all([street, city, postal_code, country]):
            raise ValueError("All address fields are required")
        object.__setattr__(self, "street", street)
        object.__setattr__(self, "city", city)
        object.__setattr__(self, "postal_code", postal_code)
        object.__setattr__(self, "country", country)

    def __eq__(self, other) -> bool:
        return (
            isinstance(other, Address)
            and self.street == other.street
            and self.city == other.city
            and self.postal_code == other.postal_code
            and self.country == other.country
        )

    def __repr__(self) -> str:
        return f"Address({self.street}, {self.city}, {self.postal_code}, {self.country})"
from domain_exceptions import InvalidOrderError


class Money:
    """Represents an immutable monetary amount tied to a currency."""

    __slots__ = ("_amount", "_currency")

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise InvalidOrderError("Money amount cannot be negative")
        self._amount = round(float(amount), 2)
        self._currency = currency

    @property
    def amount(self):
        return self._amount

    @property
    def currency(self):
        return self._currency

    def add(self, other: "Money") -> "Money":
        if other.currency != self._currency:
            raise InvalidOrderError("Currency mismatch between money values")
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor) -> "Money":
        return Money(self._amount * factor, self._currency)

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self._amount == other._amount
            and self._currency == other._currency
        )

    def __repr__(self):
        return f"Money({self._amount:.2f} {self._currency})"


class Address:
    """Represents an immutable shipping address value object."""

    def __init__(self, street, city, postal_code, country):
        if not street or not city or not country:
            raise InvalidOrderError("Address fields must not be empty")
        self.street = street
        self.city = city
        self.postal_code = postal_code
        self.country = country

    def __repr__(self):
        return f"{self.street}, {self.city}, {self.postal_code}, {self.country}"
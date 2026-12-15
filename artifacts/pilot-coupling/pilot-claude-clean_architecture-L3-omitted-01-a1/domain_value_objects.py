"""Value objects for the ordering domain: immutable objects defined by their attributes."""


class Money:
    """Represents an immutable monetary amount in a given currency."""

    def __init__(self, amount: float, currency: str = "USD"):
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = round(float(amount), 2)
        self._currency = currency

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    def add(self, other: "Money") -> "Money":
        """Add two Money instances, enforcing matching currencies."""
        if other.currency != self._currency:
            raise ValueError("Cannot add Money of different currencies")
        return Money(self._amount + other.amount, self._currency)

    def multiply(self, factor: float) -> "Money":
        """Return a new Money scaled by the given factor."""
        return Money(self._amount * factor, self._currency)

    def __eq__(self, other):
        return isinstance(other, Money) and self._amount == other.amount and self._currency == other.currency

    def __repr__(self):
        return f"Money({self._amount}, '{self._currency}')"


class Address:
    """Represents a shipping address value object."""

    def __init__(self, street: str, city: str, postal_code: str, country: str):
        if not street or not city or not postal_code or not country:
            raise ValueError("All address fields are required")
        self.street = street
        self.city = city
        self.postal_code = postal_code
        self.country = country

    def __repr__(self):
        return f"Address({self.street}, {self.city}, {self.postal_code}, {self.country})"
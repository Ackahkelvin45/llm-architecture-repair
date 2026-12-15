"""Domain value objects for the order placement feature."""


class Money:
    """Immutable value object representing a monetary amount in a given currency."""

    def __init__(self, amount: float, currency: str = "USD"):
        self.amount = float(amount)
        self.currency = currency

    def add(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor: float) -> "Money":
        return Money(self.amount * factor, self.currency)

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError(
                f"Currency mismatch: {self.currency} vs {other.currency}"
            )

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self.amount == other.amount
            and self.currency == other.currency
        )

    def __repr__(self):
        return f"Money({self.amount:.2f}, '{self.currency}')"


class Address:
    """Immutable value object representing a shipping address."""

    def __init__(self, street: str, city: str, postal_code: str, country: str):
        self.street = street
        self.city = city
        self.postal_code = postal_code
        self.country = country

    def __repr__(self):
        return f"{self.street}, {self.city}, {self.postal_code}, {self.country}"
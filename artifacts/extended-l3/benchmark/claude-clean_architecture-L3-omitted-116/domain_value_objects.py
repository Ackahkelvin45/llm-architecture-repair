class Money:
    """Immutable value object representing an amount of currency."""

    def __init__(self, amount, currency="USD"):
        if amount < 0:
            raise ValueError("amount cannot be negative")
        self.amount = round(amount, 2)
        self.currency = currency

    def add(self, other):
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor):
        return Money(self.amount * factor, self.currency)

    def _check_currency(self, other):
        if self.currency != other.currency:
            raise ValueError("currency mismatch")

    def __eq__(self, other):
        return (
            isinstance(other, Money)
            and self.amount == other.amount
            and self.currency == other.currency
        )

    def __repr__(self):
        return f"{self.amount:.2f} {self.currency}"


class Address:
    """Immutable value object representing a shipping address."""

    def __init__(self, street, city, postal_code, country):
        self.street = street
        self.city = city
        self.postal_code = postal_code
        self.country = country

    def __repr__(self):
        return f"{self.street}, {self.city}, {self.postal_code}, {self.country}"
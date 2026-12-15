"""Value objects used throughout the domain layer."""


class Money:
    """Represents an immutable amount of currency and supports basic arithmetic."""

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
            raise ValueError("Currency mismatch between Money instances")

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

    def __init__(self, street, city, zip_code, country):
        if not street or not city or not zip_code or not country:
            raise ValueError("All address fields are required")
        self.street = street
        self.city = city
        self.zip_code = zip_code
        self.country = country

    def __repr__(self):
        return f"{self.street}, {self.city}, {self.zip_code}, {self.country}"
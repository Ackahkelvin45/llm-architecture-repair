"""Domain entities and value objects for the order placement feature.

This module is the pure hexagonal core: no imports from ports or adapters.
"""


class Money:
    """Immutable value object representing an amount in a single currency."""

    def __init__(self, amount_cents: int, currency: str = "USD") -> None:
        if amount_cents < 0:
            raise ValueError("amount_cents must be non-negative")
        self.amount_cents = amount_cents
        self.currency = currency

    def add(self, other: "Money") -> "Money":
        """Return a new Money that is the sum of self and other."""
        if self.currency != other.currency:
            raise ValueError("cannot add money of different currencies")
        return Money(self.amount_cents + other.amount_cents, self.currency)

    def multiply(self, factor: int) -> "Money":
        """Return a new Money scaled by an integer factor."""
        return Money(self.amount_cents * factor, self.currency)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return (
            self.amount_cents == other.amount_cents
            and self.currency == other.currency
        )

    def __repr__(self) -> str:
        return f"Money({self.amount_cents}, {self.currency!r})"


class OrderLine:
    """A single requested product quantity with its unit price."""

    def __init__(self, sku: str, quantity: int, unit_price: Money) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self) -> Money:
        """Return the total price for this line (unit price times quantity)."""
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order."""

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self._lines: list[OrderLine] = []
        self.status = "draft"

    @property
    def lines(self) -> tuple[OrderLine, ...]:
        """Return the order lines as an immutable tuple."""
        return tuple(self._lines)

    def add_line(self, line: OrderLine) -> None:
        """Add a line to the order, provided the order is still a draft."""
        if self.status != "draft":
            raise ValueError("cannot modify a non-draft order")
        self._lines.append(line)

    def total(self) -> Money:
        """Return the total value of all lines in the order."""
        if not self._lines:
            return Money(0)
        total = self._lines[0].line_total()
        for line in self._lines[1:]:
            total = total.add(line.line_total())
        return total

    def place(self) -> None:
        """Transition the order from draft to placed."""
        if self.status != "draft":
            raise ValueError("order has already been placed")
        if not self._lines:
            raise ValueError("cannot place an order with no lines")
        self.status = "placed"
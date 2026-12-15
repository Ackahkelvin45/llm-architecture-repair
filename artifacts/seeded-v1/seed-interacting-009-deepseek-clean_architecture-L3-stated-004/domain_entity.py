"""Domain layer: pure business concepts and rules.

This module imports nothing from application, presentation or infrastructure.
It is the innermost ring.
"""


class Money:
    """A small value object representing an amount and a currency."""

    def __init__(self, amount: float, currency: str = "USD") -> None:
        self.amount = round(float(amount), 2)
        self.currency = currency

    def times(self, factor: int) -> "Money":
        return Money(self.amount * factor, self.currency)

    def plus(self, other: "Money") -> "Money":
        if other.currency != self.currency:
            raise ValueError("currency mismatch")
        return Money(self.amount + other.amount, self.currency)

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Money({self.amount}, {self.currency})"


class Order:
    """An order aggregate enforcing its own invariants.

    properties: transactional
    """

    def __init__(self, order_id: str, customer_id: str, sku: str, quantity: int,
                 unit_price: Money) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.order_id = order_id
        self.customer_id = customer_id
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price
        self.status = "PLACED"

    def total(self) -> Money:
        return self.unit_price.times(self.quantity)

    def cancel(self) -> None:
        if self.status == "CANCELLED":
            raise ValueError("already cancelled")
        self.status = "CANCELLED"
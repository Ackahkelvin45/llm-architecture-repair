"""Domain entities and value objects for the order placement feature."""
from decimal import Decimal
from enum import Enum, auto
from typing import List
import uuid


class OrderStatus(Enum):
    """Enumerates the possible lifecycle states of an Order."""
    PENDING = auto()
    PAID = auto()
    CANCELLED = auto()


class Money:
    """Represents an immutable monetary amount in a given currency."""

    def __init__(self, amount: Decimal, currency: str = "USD"):
        self.amount = Decimal(amount)
        self.currency = currency

    def add(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor: int) -> "Money":
        return Money(self.amount * factor, self.currency)

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError("Currency mismatch")

    def __eq__(self, other):
        return isinstance(other, Money) and self.amount == other.amount and self.currency == other.currency

    def __repr__(self):
        return f"Money({self.amount} {self.currency})"


class Customer:
    """Represents a customer placing an order."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderLine:
    """Represents a single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def total(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Represents a customer order composed of one or more order lines."""

    def __init__(self, customer: Customer, order_id: str = None):
        self.order_id = order_id or str(uuid.uuid4())
        self.customer = customer
        self.lines: List[OrderLine] = []
        self.status = OrderStatus.PENDING

    def add_line(self, line: OrderLine) -> None:
        self.lines.append(line)

    def total(self) -> Money:
        if not self.lines:
            return Money(Decimal("0.00"))
        currency = self.lines[0].unit_price.currency
        total = Money(Decimal("0.00"), currency)
        for line in self.lines:
            total = total.add(line.total())
        return total

    def mark_paid(self) -> None:
        self.status = OrderStatus.PAID

    def mark_cancelled(self) -> None:
        self.status = OrderStatus.CANCELLED
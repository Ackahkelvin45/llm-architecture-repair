"""Core domain entities and value objects for the order placement feature."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List


class Money:
    """Immutable value object representing an amount of money in a currency."""

    def __init__(self, amount: int, currency: str = "USD") -> None:
        if amount < 0:
            raise ValueError("Money amount cannot be negative")
        self._amount = amount
        self._currency = currency

    @property
    def amount(self) -> int:
        """Return the numeric amount in minor units (e.g. cents)."""
        return self._amount

    @property
    def currency(self) -> str:
        """Return the ISO currency code."""
        return self._currency

    def add(self, other: "Money") -> "Money":
        """Return a new Money that is the sum of this and another Money."""
        if self._currency != other._currency:
            raise ValueError("Cannot add money of different currencies")
        return Money(self._amount + other._amount, self._currency)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount == other._amount and self._currency == other._currency

    def __repr__(self) -> str:
        return f"Money({self._amount} {self._currency})"


@dataclass(frozen=True)
class OrderLine:
    """A single line item within an order."""

    product_id: str
    quantity: int
    unit_price: Money

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("Order line quantity must be positive")

    def line_total(self) -> Money:
        """Return the total price for this line (unit price times quantity)."""
        return Money(self.unit_price.amount * self.quantity, self.unit_price.currency)


class Order:
    """Aggregate root representing a customer order and its lifecycle."""

    STATUS_DRAFT = "DRAFT"
    STATUS_PLACED = "PLACED"
    STATUS_CANCELLED = "CANCELLED"

    def __init__(self, order_id: str, customer_id: str) -> None:
        if not order_id:
            raise ValueError("Order id is required")
        if not customer_id:
            raise ValueError("Customer id is required")
        self._order_id = order_id
        self._customer_id = customer_id
        self._lines: List[OrderLine] = []
        self._status = Order.STATUS_DRAFT
        self._placed_at: datetime | None = None

    @property
    def order_id(self) -> str:
        """Return the unique identifier of the order."""
        return self._order_id

    @property
    def customer_id(self) -> str:
        """Return the identifier of the customer who owns the order."""
        return self._customer_id

    @property
    def status(self) -> str:
        """Return the current lifecycle status of the order."""
        return self._status

    @property
    def lines(self) -> List[OrderLine]:
        """Return a shallow copy of the order lines."""
        return list(self._lines)

    @property
    def placed_at(self) -> datetime | None:
        """Return the timestamp when the order was placed, if any."""
        return self._placed_at

    def add_line(self, product_id: str, quantity: int, unit_price: Money) -> OrderLine:
        """Add a line item to a draft order and return the created line."""
        if self._status != Order.STATUS_DRAFT:
            raise ValueError("Cannot modify an order that is not in draft")
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        if not product_id:
            raise ValueError("Product id is required")
        line = OrderLine(product_id=product_id, quantity=quantity, unit_price=unit_price)
        self._lines.append(line)
        return line

    def total(self) -> Money:
        """Return the total value of all lines in the order."""
        total = Money(0)
        for line in self._lines:
            total = total.add(line.line_total())
        return total

    def place(self) -> None:
        """Transition the order from draft to placed, enforcing invariants."""
        if self._status != Order.STATUS_DRAFT:
            raise ValueError("Only draft orders can be placed")
        if not self._lines:
            raise ValueError("Cannot place an order with no lines")
        self._status = Order.STATUS_PLACED
        self._placed_at = datetime.now(timezone.utc)
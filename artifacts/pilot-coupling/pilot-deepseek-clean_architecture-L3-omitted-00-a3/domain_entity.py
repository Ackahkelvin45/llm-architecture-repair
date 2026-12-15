"""Core domain entities and value objects for the ordering domain."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


class DomainError(Exception):
    """Base class for violations of domain invariants."""


@dataclass(frozen=True)
class Money:
    """An immutable monetary amount expressed in minor units."""

    amount: int
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise DomainError("money cannot be negative")

    def plus(self, other: "Money") -> "Money":
        """Return the sum of this amount and `other`."""
        self._assert_same_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def times(self, factor: int) -> "Money":
        """Return this amount scaled by an integer `factor`."""
        if factor < 0:
            raise DomainError("cannot scale by a negative factor")
        return Money(self.amount * factor, self.currency)

    def apply_percentage(self, percent: int) -> "Money":
        """Return this amount reduced/raised by `percent` (may be negative)."""
        delta = self.amount * percent // 100
        return Money(max(self.amount - delta, 0), self.currency)

    def _assert_same_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise DomainError("cannot combine different currencies")


@dataclass(frozen=True)
class Sku:
    """Stock keeping unit identifier."""

    value: str

    def __post_init__(self) -> None:
        if not self.value or not self.value.strip():
            raise DomainError("sku must not be empty")


@dataclass(frozen=True)
class CustomerId:
    """Identifier of a customer placing orders."""

    value: str

    def __post_init__(self) -> None:
        if not self.value or not self.value.strip():
            raise DomainError("customer id must not be empty")


@dataclass(frozen=True)
class OrderId:
    """Identifier assigned to a placed order."""

    value: str


@dataclass(frozen=True)
class Product:
    """A sellable product."""

    sku: Sku
    name: str


@dataclass(frozen=True)
class OrderLine:
    """A single requested quantity of a product at a fixed price."""

    sku: Sku
    product_name: str
    quantity: int
    unit_price: Money

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise DomainError("line quantity must be positive")

    def subtotal(self) -> Money:
        """Return the extended price for this line."""
        return self.unit_price.times(self.quantity)


@dataclass
class Order:
    """Aggregate root representing a customer's order."""

    identity: OrderId
    customer_id: CustomerId
    _lines: List[OrderLine] = field(default_factory=list)
    _total: Money = field(default_factory=lambda: Money(0))

    @property
    def lines(self) -> List[OrderLine]:
        """Read-only view of the order lines."""
        return list(self._lines)

    @property
    def total(self) -> Money:
        """The final total for this order."""
        return self._total

    def add_line(self, line: OrderLine) -> None:
        """Append `line` to the order."""
        self._lines.append(line)

    def set_total(self, total: Money) -> None:
        """Record the priced total for the order."""
        self._total = total

    def is_empty(self) -> bool:
        """Return True when the order carries no lines."""
        return not self._lines
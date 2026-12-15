"""Domain layer: pure business entities and rules, no external dependencies."""

from dataclasses import dataclass, field
from typing import List


class DomainError(Exception):
    """Base class for business rule violations raised by the domain layer."""


@dataclass(frozen=True)
class Money:
    """An immutable value object representing an amount of money in minor units."""

    amount_cents: int
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.amount_cents < 0:
            raise DomainError("Money amount cannot be negative")

    def add(self, other: "Money") -> "Money":
        """Return a new Money equal to the sum of this value and another."""
        if self.currency != other.currency:
            raise DomainError("Cannot add money of different currencies")
        return Money(self.amount_cents + other.amount_cents, self.currency)


@dataclass
class OrderLine:
    """A single line item within an order."""

    sku: str
    quantity: int
    unit_price: Money

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise DomainError("Order line quantity must be positive")


@dataclass
class Order:
    """Aggregate root representing a customer order awaiting placement."""

    order_id: str
    customer_id: str
    lines: List[OrderLine] = field(default_factory=list)
    placed: bool = False

    def add_line(self, line: OrderLine) -> None:
        """Append a line item to the order."""
        if self.placed:
            raise DomainError("Cannot modify an order that has already been placed")
        self.lines.append(line)

    def total(self) -> Money:
        """Compute the total price of all line items in the order."""
        total = Money(0)
        for line in self.lines:
            total = total.add(Money(line.unit_price.amount_cents * line.quantity,
                                    line.unit_price.currency))
        return total

    def place(self) -> None:
        """Mark the order as placed, enforcing that it is non-empty."""
        if not self.lines:
            raise DomainError("Cannot place an empty order")
        if self.placed:
            raise DomainError("Order has already been placed")
        self.placed = True


class DomainPolicy:
    """Central place for business rules that span entities."""

    MINIMUM_ORDER_CENTS = 500

    @staticmethod
    def validate_order_meets_minimum(order: Order) -> None:
        """Ensure the order total meets the configured minimum order value."""
        if order.total().amount_cents < DomainPolicy.MINIMUM_ORDER_CENTS:
            raise DomainError(
                f"Order total must be at least {DomainPolicy.MINIMUM_ORDER_CENTS} cents"
            )
"""Domain layer: core entities, value objects and domain errors."""
from dataclasses import dataclass, field
from typing import List
import uuid


class DomainError(Exception):
    """Raised when a domain invariant or rule is violated."""


@dataclass(frozen=True)
class Money:
    """Immutable monetary value object."""

    amount: float

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise DomainError("money amount cannot be negative")

    def multiply(self, factor: int) -> "Money":
        """Return a new Money scaled by an integer factor."""
        return Money(self.amount * factor)

    def add(self, other: "Money") -> "Money":
        """Return a new Money as the sum of two amounts."""
        return Money(self.amount + other.amount)


@dataclass
class OrderLine:
    """A single order line item."""

    sku: str
    quantity: int
    unit_price: Money

    def subtotal(self) -> Money:
        """Return the total value of this line."""
        return self.unit_price.multiply(self.quantity)


@dataclass
class Order:
    """Aggregate root representing a customer order."""

    order_id: str
    customer_id: str
    lines: List[OrderLine]
    status: str = "draft"
    discount: Money = field(default_factory=lambda: Money(0.0))

    @staticmethod
    def create(customer_id: str, lines: List[OrderLine]) -> "Order":
        """Factory that creates a fresh draft order with a generated id."""
        if not lines:
            raise DomainError("an order needs at least one line")
        return Order(
            order_id=str(uuid.uuid4()),
            customer_id=customer_id,
            lines=lines,
        )

    def total(self) -> Money:
        """Return the order total minus any applied discount."""
        gross = Money(0.0)
        for line in self.lines:
            gross = gross.add(line.subtotal())
        return Money(gross.amount - self.discount.amount)

    def apply_discount(self, discount: Money) -> None:
        """Apply a discount, guard against negative totals."""
        if discount.amount > self.gross_total().amount:
            raise DomainError("discount cannot exceed gross total")
        self.discount = discount

    def gross_total(self) -> Money:
        """Return the order total before discounts."""
        gross = Money(0.0)
        for line in self.lines:
            gross = gross.add(line.subtotal())
        return gross

    def confirm(self) -> None:
        """Transition a draft order into the confirmed state."""
        if self.status != "draft":
            raise DomainError("only draft orders can be confirmed")
        self.status = "confirmed"


@dataclass(frozen=True)
class OrderReceipt:
    """Read-only summary produced after a successful placement."""

    order_id: str
    total: float
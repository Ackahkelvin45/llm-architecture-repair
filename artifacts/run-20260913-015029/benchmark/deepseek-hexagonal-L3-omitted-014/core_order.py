"""Core domain model for the order placement feature.

Pure business rules live here. Nothing in this module knows about
HTTP, databases, or any other external technology.
"""

from dataclasses import dataclass, field


class DomainError(Exception):
    """Base class for all domain-level violations."""


class InvalidQuantityError(DomainError):
    """Raised when an order line quantity is not positive."""


@dataclass(frozen=True)
class OrderLine:
    """A single product request inside an order."""

    sku: str
    quantity: int
    unit_price: float

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise InvalidQuantityError(
                f"quantity for {self.sku!r} must be positive"
            )
        if self.unit_price < 0:
            raise DomainError("unit price cannot be negative")

    @property
    def total(self) -> float:
        """Line total derived from quantity and unit price."""
        return self.quantity * self.unit_price


@dataclass
class Order:
    """An aggregate root that groups order lines for one customer."""

    customer_id: str
    lines: list[OrderLine] = field(default_factory=list)
    confirmed: bool = False

    def add_line(self, line: OrderLine) -> None:
        """Append a validated line to this order."""
        self.lines.append(line)

    @property
    def total(self) -> float:
        """Sum of every line total on the order."""
        return sum(line.total for line in self.lines)

    def confirm(self) -> None:
        """Mark the order as placed, rejecting empty orders."""
        if not self.lines:
            raise DomainError("cannot confirm an order with no lines")
        self.confirmed = True
"""Core domain entities for the order placement feature.

These objects live at the centre of the hexagon and contain the business
rules that are independent of any framework or transport mechanism.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class OrderLine:
    """A single line item belonging to an order.

    Immutable value object describing what was ordered and how many units
    of it are required.
    """

    sku: str
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("Order line quantity must be positive")
        if not self.sku:
            raise ValueError("Order line sku must not be empty")


@dataclass
class Order:
    """An order aggregate holding a collection of order lines.

    Encapsulates the invariants that govern how lines may be added and how
    the current total quantity is derived.
    """

    reference: str
    lines: List[OrderLine] = field(default_factory=list)

    def add_line(self, sku: str, quantity: int) -> None:
        """Add a new line to the order after validating it."""
        self.lines.append(OrderLine(sku=sku, quantity=quantity))

    @property
    def total_quantity(self) -> int:
        """Return the sum of quantities across every line in the order."""
        return sum(line.quantity for line in self.lines)
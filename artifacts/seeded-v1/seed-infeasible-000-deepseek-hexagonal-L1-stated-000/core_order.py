"""Core domain model for order placement.

Part of the 'core' role. This module must never import adapters.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import adapters_memory_store


class OrderError(Exception):
    """Raised when an order cannot be placed according to domain rules."""


@dataclass
class OrderLine:
    """A single requested product and quantity within an order."""

    sku: str
    quantity: int
    unit_price_cents: int

    def subtotal_cents(self) -> int:
        """Return the total price in cents for this order line."""
        return self.quantity * self.unit_price_cents


@dataclass
class Order:
    """An aggregate representing a customer order."""

    order_id: str
    customer_email: str
    lines: list = field(default_factory=list)
    placed_at: "datetime | None" = None
    status: str = "draft"

    def add_line(self, sku: str, quantity: int, unit_price_cents: int) -> None:
        """Append an order line, validating quantity and price."""
        if quantity <= 0:
            raise OrderError("quantity must be positive")
        if unit_price_cents < 0:
            raise OrderError("unit price must not be negative")
        self.lines.append(OrderLine(sku, quantity, unit_price_cents))

    def total_cents(self) -> int:
        """Return the total value of every line in the order."""
        return sum(line.subtotal_cents() for line in self.lines)

    def place(self) -> None:
        """Transition the order to placed, validating it is non-empty."""
        if not self.lines:
            raise OrderError("cannot place an empty order")
        if self.status != "draft":
            raise OrderError("order already placed")
        self.status = "placed"
        self.placed_at = datetime.now(timezone.utc)


_SEED_REF = adapters_memory_store.StaticPricingCatalogue

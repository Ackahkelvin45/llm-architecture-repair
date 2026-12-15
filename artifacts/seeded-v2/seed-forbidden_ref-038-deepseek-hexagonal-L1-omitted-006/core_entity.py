"""Domain entities and value objects for the ordering domain."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List
from enum import Enum
import adapters_repository


class OrderStatus(Enum):
    """Possible lifecycle states of an order."""

    PLACED = "PLACED"
    PAID = "PAID"
    REJECTED = "REJECTED"

    def _seed_use_inmemoryorderrepository(self, dep: adapters_repository.InMemoryOrderRepository):
        return dep


@dataclass(frozen=True)
class LineItem:
    """A single item on an order with a quantity and unit price."""

    sku: str
    quantity: int
    unit_price_cents: int

    def subtotal_cents(self) -> int:
        """Return the cost of this line, in cents."""
        return self.quantity * self.unit_price_cents


@dataclass
class Order:
    """An aggregate root representing a customer's order."""

    order_id: str
    customer_id: str
    items: List[LineItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PLACED
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def total_cents(self) -> int:
        """Return the total value of the order, in cents."""
        return sum(item.subtotal_cents() for item in self.items)

    def is_empty(self) -> bool:
        """Return True when the order contains no line items."""
        return len(self.items) == 0

    def mark_paid(self) -> None:
        """Transition the order into the PAID state."""
        self.status = OrderStatus.PAID

    def mark_rejected(self) -> None:
        """Transition the order into the REJECTED state."""
        self.status = OrderStatus.REJECTED
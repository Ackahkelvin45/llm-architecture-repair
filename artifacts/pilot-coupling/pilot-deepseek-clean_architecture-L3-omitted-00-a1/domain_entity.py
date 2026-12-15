"""Domain layer: entities and value objects for the ordering domain.

The entity module holds the pure business model. Entities enforce invariants
and raise domain events; they have no knowledge of persistence, transport, or
frameworks.
"""

from __future__ import annotations

from typing import Any, Dict, List


class OrderLine:
    """A value object describing a single line item within an order.

    Immutable once constructed. Encapsulates the multiplication of unit price
    by quantity so the aggregate never duplicates that logic.
    """

    def __init__(self, sku: str, quantity: int, unit_price: float) -> None:
        """Create a validated order line.

        Args:
            sku: Stock keeping unit identifier.
            quantity: Positive number of units ordered.
            unit_price: Non-negative price per unit.

        Raises:
            ValueError: If quantity or unit price is invalid.
        """
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must be non-negative")
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self) -> float:
        """Return the extended price for this line."""
        return round(self.quantity * self.unit_price, 2)


class Order:
    """Aggregate root representing a customer order.

    The aggregate guards the invariant that only confirmed, non-empty orders
    may be persisted, and it accumulates domain events to be published by the
    application layer.
    """

    def __init__(self, order_id: str, customer_id: str, lines: List[OrderLine]) -> None:
        """Construct an order aggregate.

        Args:
            order_id: Unique identifier for the order.
            customer_id: Identifier of the owning customer.
            lines: The order lines; must be non-empty.

        Raises:
            ValueError: If no lines are supplied.
        """
        if not lines:
            raise ValueError("order must contain at least one line")
        self.order_id = order_id
        self.customer_id = customer_id
        self.lines = lines
        self.status = "draft"
        self._events: List[Dict[str, Any]] = []

    @property
    def total(self) -> float:
        """Return the order total across all lines."""
        return round(sum(line.subtotal for line in self.lines), 2)

    def confirm(self) -> None:
        """Transition the order to confirmed and record a domain event.

        Raises:
            ValueError: If the order is not in the draft state.
        """
        if self.status != "draft":
            raise ValueError(f"cannot confirm order in state {self.status}")
        self.status = "confirmed"
        self._events.append(
            {
                "type": "OrderConfirmed",
                "order_id": self.order_id,
                "customer_id": self.customer_id,
                "total": self.total,
            }
        )

    def pull_events(self) -> List[Dict[str, Any]]:
        """Return pending domain events and clear the internal buffer."""
        events = list(self._events)
        self._events.clear()
        return events
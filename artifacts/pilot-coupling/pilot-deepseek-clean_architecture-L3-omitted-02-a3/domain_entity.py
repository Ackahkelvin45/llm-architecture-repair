"""Domain layer: pure entity definitions with no outward dependencies."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any, Dict

from domain_value_objects import Money, Quantity


@dataclass
class Order:
    """An order aggregate root tracking a single customer purchase."""

    order_id: str
    customer_id: str
    sku: str
    quantity: Quantity
    unit_price: Money
    status: str = "placed"
    tags: list = field(default_factory=list)

    @classmethod
    def create(cls, customer_id: str, sku: str, quantity: int, unit_price: float) -> "Order":
        """Factory that builds a valid order aggregate from primitive inputs."""
        return cls(
            order_id=str(uuid.uuid4()),
            customer_id=customer_id,
            sku=sku,
            quantity=Quantity(quantity),
            unit_price=Money(unit_price),
        )

    @property
    def total(self) -> Money:
        """Return the monetary total for the order line."""
        return self.unit_price.multiply(self.quantity.value)

    def to_snapshot(self) -> Dict[str, Any]:
        """Return a plain-data snapshot suitable for event payloads."""
        return {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "sku": self.sku,
            "quantity": self.quantity.value,
            "unit_price": self.unit_price.amount,
            "total": self.total.amount,
            "status": self.status,
        }

    def to_summary(self) -> Dict[str, Any]:
        """Return a read-model summary for presentation responses."""
        return self.to_snapshot()
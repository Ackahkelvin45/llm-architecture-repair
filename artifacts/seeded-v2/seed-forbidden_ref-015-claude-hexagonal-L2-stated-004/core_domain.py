"""Core domain module.

Contains the fundamental domain entities of the order-placement feature.
This module belongs to the CORE layer and must never depend on ports or
adapters -- it only expresses business concepts.
"""

from dataclasses import dataclass, field
from enum import Enum
import itertools


class OrderStatus(Enum):
    """Enumeration of the possible lifecycle states of an Order."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


_id_counter = itertools.count(1)


@dataclass
class Order:
    """Represents a customer order.

    properties: entity
    """

    customer_name: str
    item: str
    quantity: int
    status: OrderStatus = OrderStatus.PENDING
    order_id: int = field(default_factory=lambda: next(_id_counter))

    def confirm(self) -> None:
        """Move the order into the CONFIRMED state."""
        self.status = OrderStatus.CONFIRMED

    def cancel(self) -> None:
        """Move the order into the CANCELLED state."""
        self.status = OrderStatus.CANCELLED

    def to_dict(self) -> dict:
        """Serialize the order to a plain dictionary."""
        return {
            "order_id": self.order_id,
            "customer_name": self.customer_name,
            "item": self.item,
            "quantity": self.quantity,
            "status": self.status.value,
        }
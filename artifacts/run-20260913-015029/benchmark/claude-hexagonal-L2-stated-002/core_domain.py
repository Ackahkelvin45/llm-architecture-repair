"""Domain layer: entities, value objects and outbound (secondary) port
interfaces that the application core depends on. Nothing here may import
adapters or ports modules."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional
import uuid


class OrderStatus(Enum):
    """Enumeration of the possible lifecycle states of an Order."""
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class OrderItem:
    """Value object representing a single line item in an order.

    properties: immutable
    """
    sku: str
    quantity: int
    unit_price: float

    @property
    def subtotal(self) -> float:
        return round(self.quantity * self.unit_price, 2)


@dataclass
class Order:
    """Domain entity representing a customer order.

    The entity enforces its own invariants (e.g. must contain at least
    one item) and exposes behaviour to transition its own state.
    """
    customer_name: str
    items: List[OrderItem]
    order_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: OrderStatus = OrderStatus.PENDING

    def __post_init__(self):
        if not self.items:
            raise ValueError("An order must contain at least one item")

    @property
    def total(self) -> float:
        return round(sum(item.subtotal for item in self.items), 2)

    def confirm(self) -> None:
        if self.status != OrderStatus.PENDING:
            raise ValueError("Only pending orders can be confirmed")
        self.status = OrderStatus.CONFIRMED

    def reject(self) -> None:
        if self.status != OrderStatus.PENDING:
            raise ValueError("Only pending orders can be rejected")
        self.status = OrderStatus.REJECTED


class OrderRepository(ABC):
    """Secondary (driven) port interface defined by the core.

    Any adapter that persists orders must implement this interface.
    This interface lives inside the core module on purpose, so that
    adapters can depend on core-defined abstractions without needing to
    import the separate 'ports' layer.
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist an order."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Retrieve an order by its id."""
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List[Order]:
        """Return every stored order."""
        raise NotImplementedError
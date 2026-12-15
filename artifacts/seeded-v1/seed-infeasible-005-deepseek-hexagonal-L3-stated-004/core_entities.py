"""Core domain entities for the inventory reservation feature.

These entities hold the business invariants and know nothing about
frameworks, transport, or persistence mechanisms.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict
import adapters_store


@dataclass
class core_Product:
    """A sellable product with available stock.

    properties: stateful
    """

    sku: str
    name: str
    unit_price: float
    stock: int = 0

    def has_stock_for(self, quantity: int) -> bool:
        """Report whether the requested quantity can be reserved."""
        return quantity > 0 and self.stock >= quantity

    def debit(self, quantity: int) -> None:
        """Remove reserved units from available stock."""
        if not self.has_stock_for(quantity):
            raise ValueError(f"insufficient stock for {self.sku}")
        self.stock -= quantity


@dataclass
class core_Reservation:
    """A confirmed reservation of a product quantity for a customer.

    properties: stateful
    """

    reservation_id: str
    sku: str
    quantity: int
    customer: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    def total(self, unit_price: float) -> float:
        """Compute the monetary total for this reservation."""
        return round(self.quantity * unit_price, 2)


_SEED_REF = adapters_store.adapters_InMemoryStore

"""Application layer: data transfer objects crossing the application boundary."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class PlaceOrderRequest:
    """Immutable input DTO describing a request to place an order."""

    customer_id: str
    sku: str
    quantity: int
    unit_price: float

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "PlaceOrderRequest":
        """Construct the DTO from an untrusted raw dictionary."""
        return cls(
            customer_id=str(payload["customer_id"]),
            sku=str(payload["sku"]),
            quantity=int(payload["quantity"]),
            unit_price=float(payload["unit_price"]),
        )
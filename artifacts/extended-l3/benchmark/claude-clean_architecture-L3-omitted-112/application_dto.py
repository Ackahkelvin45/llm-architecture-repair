"""Data transfer objects used at the application boundary."""
from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class OrderItemRequestDTO:
    """Input data describing a single item requested for an order."""

    product_id: str
    name: str
    unit_price: str
    quantity: int


@dataclass(frozen=True)
class PlaceOrderRequestDTO:
    """Input data required to place a new order."""

    customer_id: str
    currency: str
    items: List[OrderItemRequestDTO] = field(default_factory=list)


@dataclass(frozen=True)
class OrderItemResponseDTO:
    """Output representation of an order line item."""

    product_id: str
    name: str
    unit_price: str
    quantity: int
    subtotal: str


@dataclass(frozen=True)
class OrderResponseDTO:
    """Output representation of an order returned to callers."""

    order_id: str
    customer_id: str
    status: str
    currency: str
    total: str
    items: List[OrderItemResponseDTO] = field(default_factory=list)
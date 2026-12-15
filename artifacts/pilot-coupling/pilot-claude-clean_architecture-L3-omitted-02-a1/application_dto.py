"""Data Transfer Objects used at the application layer boundary."""

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class OrderItemRequest:
    """Represents a requested line item when placing an order."""

    product_id: str
    quantity: int


@dataclass(frozen=True)
class PlaceOrderRequest:
    """Input DTO for the PlaceOrder use case."""

    customer_id: str
    street: str
    city: str
    postal_code: str
    country: str
    items: List[OrderItemRequest] = field(default_factory=list)


@dataclass(frozen=True)
class OrderItemResponse:
    """Output DTO describing a single order line item."""

    product_id: str
    quantity: int
    unit_price_cents: int
    subtotal_cents: int


@dataclass(frozen=True)
class OrderResponse:
    """Output DTO summarising the state of an order."""

    order_id: str
    customer_id: str
    status: str
    currency: str
    total_cents: int
    items: List[OrderItemResponse]
    transaction_id: str = ""
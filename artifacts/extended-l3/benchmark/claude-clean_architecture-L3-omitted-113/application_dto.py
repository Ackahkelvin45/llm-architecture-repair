"""Data transfer objects used at the boundary of the application layer."""

from dataclasses import dataclass
from typing import List


@dataclass
class OrderItemRequest:
    """DTO describing a single requested order line item."""

    product_id: str
    quantity: int


@dataclass
class PlaceOrderRequest:
    """DTO carrying the data needed to execute the place-order use case."""

    customer_id: str
    items: List[OrderItemRequest]


@dataclass
class OrderItemResponse:
    """DTO describing a single order line item returned to callers."""

    product_id: str
    quantity: int
    unit_price: float
    subtotal: float


@dataclass
class OrderResponse:
    """DTO representing an order returned to presentation-layer callers."""

    order_id: str
    customer_id: str
    status: str
    items: List[OrderItemResponse]
    total: float
    currency: str
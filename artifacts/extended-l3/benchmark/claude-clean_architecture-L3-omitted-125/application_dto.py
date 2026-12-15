"""Data Transfer Objects used at the application boundary.

DTOs decouple the application use cases from both the domain entities
and the presentation layer's raw request/response formats.
"""
from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderItemRequest:
    """Represents a requested line item for placing an order."""
    product_id: str
    quantity: int


@dataclass
class PlaceOrderRequest:
    """Input DTO for placing a new order."""
    customer_id: str
    items: List[OrderItemRequest] = field(default_factory=list)


@dataclass
class OrderItemResponse:
    """Output DTO describing a persisted order line item."""
    product_id: str
    quantity: int
    unit_price: str
    subtotal: str


@dataclass
class PlaceOrderResponse:
    """Output DTO returned after a successful order use case."""
    order_id: str
    customer_id: str
    status: str
    items: List[OrderItemResponse]
    total: str
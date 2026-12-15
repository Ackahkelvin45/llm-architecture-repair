"""Data Transfer Objects used at the application boundary.

These decouple the use-case layer's inputs/outputs from both the
domain entities and the presentation layer's raw formats.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderItemRequest:
    """Represents a single requested line item when placing an order."""

    product_id: str
    name: str
    unit_price: str
    quantity: int


@dataclass
class PlaceOrderRequest:
    """Input DTO for the PlaceOrder use case."""

    customer_id: str
    currency: str
    items: List[OrderItemRequest] = field(default_factory=list)


@dataclass
class PlaceOrderResponse:
    """Output DTO returned after successfully placing an order."""

    order_id: str
    status: str
    total_amount: str
    currency: str
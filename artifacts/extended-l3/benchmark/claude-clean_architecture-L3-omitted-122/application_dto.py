"""Data transfer objects used at the boundary of the application layer."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderItemRequest:
    """Data transfer object describing a requested order line item."""
    product_id: str
    quantity: int


@dataclass
class PlaceOrderRequest:
    """Data transfer object carrying all data needed to place an order."""
    customer_id: str
    items: List[OrderItemRequest] = field(default_factory=list)
    currency: str = "USD"


@dataclass
class PlaceOrderResponse:
    """Data transfer object describing the outcome of placing an order."""
    order_id: str
    status: str
    total_amount: float
    currency: str
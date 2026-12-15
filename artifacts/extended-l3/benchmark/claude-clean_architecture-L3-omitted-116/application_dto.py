from dataclasses import dataclass
from typing import List


@dataclass
class OrderItemRequest:
    """Data transfer object describing a requested order line item."""
    product_id: str
    quantity: int


@dataclass
class PlaceOrderRequest:
    """Data transfer object describing an incoming order placement request."""
    customer_id: str
    items: List[OrderItemRequest]


@dataclass
class OrderItemResponse:
    """Data transfer object describing an order line item within a response."""
    product_id: str
    quantity: int
    subtotal: str


@dataclass
class OrderResponse:
    """Data transfer object describing the outcome of placing or fetching an order."""
    order_id: str
    customer_id: str
    status: str
    total: str
    items: List[OrderItemResponse]
from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderItemRequest:
    """Data transfer object describing a single item within a place-order request."""
    product_id: str
    name: str
    unit_price: float
    quantity: int
    currency: str = "USD"


@dataclass
class PlaceOrderRequest:
    """Data transfer object describing an incoming request to place an order."""
    customer_id: str
    items: List[OrderItemRequest] = field(default_factory=list)
    currency: str = "USD"


@dataclass
class OrderItemResponse:
    """Data transfer object describing a single line item within an order response."""
    product_id: str
    name: str
    unit_price: float
    quantity: int
    subtotal: float


@dataclass
class OrderResponse:
    """Data transfer object representing an order state returned to external callers."""
    order_id: str
    customer_id: str
    status: str
    total_amount: float
    currency: str
    items: List[OrderItemResponse] = field(default_factory=list)
from dataclasses import dataclass
from typing import List


@dataclass
class OrderItemRequest:
    """Data transfer object describing a requested line item."""
    product_id: str
    quantity: int


@dataclass
class PlaceOrderRequest:
    """Data transfer object carrying the data needed to place an order."""
    customer_id: str
    items: List[OrderItemRequest]


@dataclass
class OrderItemResponse:
    """Data transfer object describing an order line item in responses."""
    product_id: str
    product_name: str
    unit_price: float
    quantity: int
    line_total: float


@dataclass
class OrderResponse:
    """Data transfer object describing an order returned to callers."""
    order_id: str
    customer_id: str
    status: str
    items: List[OrderItemResponse]
    total_amount: float
    currency: str
from dataclasses import dataclass
from typing import List


@dataclass
class OrderItemRequest:
    """Data transfer object describing a requested product/quantity pair."""
    product_id: str
    quantity: int


@dataclass
class PlaceOrderRequest:
    """Data transfer object carrying the input data needed to place an order."""
    order_id: str
    customer_id: str
    customer_name: str
    customer_email: str
    items: List[OrderItemRequest]


@dataclass
class PlaceOrderResponse:
    """Data transfer object carrying the outcome of a successfully placed order."""
    order_id: str
    status: str
    total_amount: float
    currency: str
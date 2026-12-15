from dataclasses import dataclass
from typing import List


@dataclass
class OrderItemDTO:
    """Data transfer object describing a single requested order line item."""

    product_id: str
    quantity: int
    unit_price: str
    currency: str = "USD"


@dataclass
class PlaceOrderRequest:
    """Data transfer object carrying the input needed to place an order."""

    customer_id: str
    items: List[OrderItemDTO]


@dataclass
class PlaceOrderResponse:
    """Data transfer object describing the result of successfully placing an order."""

    order_id: str
    status: str
    total_amount: str
    currency: str


@dataclass
class OrderStatusResponse:
    """Data transfer object describing the current status of an order."""

    order_id: str
    status: str
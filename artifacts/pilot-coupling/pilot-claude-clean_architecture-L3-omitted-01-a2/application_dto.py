from dataclasses import dataclass
from typing import List


@dataclass
class OrderItemRequestDTO:
    """Data transfer object representing a single requested order item."""
    product_id: str
    product_name: str
    quantity: int
    unit_price: float


@dataclass
class PlaceOrderRequestDTO:
    """Data transfer object carrying the data needed to place a new order."""
    customer_id: str
    items: List[OrderItemRequestDTO]


@dataclass
class OrderItemResponseDTO:
    """Data transfer object representing a single order item in a response."""
    product_id: str
    product_name: str
    quantity: int
    unit_price: float
    subtotal: float


@dataclass
class OrderResponseDTO:
    """Data transfer object representing a full order in an outbound response."""
    order_id: str
    customer_id: str
    status: str
    items: List[OrderItemResponseDTO]
    total_amount: float
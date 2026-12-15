from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderItemRequestDTO:
    """Data transfer object representing a requested order line item."""
    product_id: str
    quantity: int


@dataclass
class CreateOrderRequestDTO:
    """Data transfer object representing an incoming order-placement request."""
    customer_id: str
    items: List[OrderItemRequestDTO] = field(default_factory=list)


@dataclass
class OrderItemResponseDTO:
    """Data transfer object representing a line item within an order response."""
    product_id: str
    product_name: str
    unit_price: str
    quantity: int
    subtotal: str


@dataclass
class OrderResponseDTO:
    """Data transfer object representing the outward-facing view of an order."""
    order_id: str
    customer_id: str
    status: str
    items: List[OrderItemResponseDTO]
    total: str
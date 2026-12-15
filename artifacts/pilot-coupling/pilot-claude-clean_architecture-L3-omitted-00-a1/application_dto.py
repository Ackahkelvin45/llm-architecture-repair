"""Data transfer objects used at the application boundary."""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import List


@dataclass
class PlaceOrderItemDTO:
    """DTO describing a single item requested to be placed in an order."""

    product_id: str
    name: str
    unit_price: Decimal
    quantity: int


@dataclass
class PlaceOrderRequest:
    """DTO describing an incoming request to place a new order."""

    customer_id: str
    currency: str
    items: List[PlaceOrderItemDTO] = field(default_factory=list)


@dataclass
class OrderResponse:
    """DTO representing the outward-facing view of an Order."""

    order_id: str
    customer_id: str
    status: str
    total_amount: Decimal
    currency: str

    @classmethod
    def from_order(cls, order) -> "OrderResponse":
        """Build an OrderResponse from a domain Order entity."""
        total = order.total()
        return cls(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            total_amount=total.amount,
            currency=total.currency,
        )
"""Domain layer: business rules governing whether an order may be placed."""
from __future__ import annotations

from typing import List

from application_dto import PlaceOrderRequest
from domain_entity import Order
from infrastructure_exceptions import DomainError, ValidationError


class OrderPolicy:
    """Encapsulates the rules that decide if an order is acceptable."""

    def __init__(self, max_quantity: int = 100) -> None:
        """Configure the policy with an upper bound on order size."""
        self._max_quantity = max_quantity

    def validate_request(self, request: PlaceOrderRequest) -> None:
        """Reject requests that violate field-level business constraints."""
        if not request.customer_id.strip():
            raise ValidationError("customer_id is required")
        if not request.sku.strip():
            raise ValidationError("sku is required")
        if request.quantity > self._max_quantity:
            raise ValidationError(
                f"quantity exceeds the maximum of {self._max_quantity}"
            )
        if request.unit_price <= 0:
            raise ValidationError("unit_price must be positive")

    def check_duplicate(self, order: Order, existing: List[Order]) -> None:
        """Reject an order whose SKU and quantity duplicate an existing one."""
        for candidate in existing:
            if candidate.sku == order.sku and candidate.quantity.value == order.quantity.value:
                raise DomainError(
                    f"duplicate order for sku {order.sku} with the same quantity"
                )
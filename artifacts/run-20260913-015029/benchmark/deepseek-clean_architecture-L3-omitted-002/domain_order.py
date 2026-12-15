"""Domain layer holding core entities, value objects and pricing rules."""

from dataclasses import dataclass, field
from enum import Enum


class OrderStatus(Enum):
    """Lifecycle states an order can occupy."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    PAYMENT_FAILED = "PAYMENT_FAILED"


class PricingPolicy:
    """Domain policy computing an order total with tiered discounts."""

    def calculate(self, order: "Order") -> float:
        """Compute the payable total for the supplied order."""
        gross = order.quantity * order.unit_price
        if order.quantity >= 10:
            return round(gross * 0.9, 2)
        if order.quantity >= 5:
            return round(gross * 0.95, 2)
        return round(gross, 2)


@dataclass
class Order:
    """Aggregate root representing a customer order."""

    order_id: str
    customer_id: str
    sku: str
    quantity: int
    unit_price: float
    total: float = 0.0
    status: OrderStatus = OrderStatus.PENDING

    def is_valid(self) -> bool:
        """Return True when the order satisfies essential domain invariants."""
        return (
            bool(self.customer_id)
            and bool(self.sku)
            and self.quantity > 0
            and self.unit_price >= 0
        )
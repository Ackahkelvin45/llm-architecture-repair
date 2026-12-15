"""Domain layer: pure business entities and value objects, no I/O."""
from dataclasses import dataclass


@dataclass(frozen=True)
class OrderRequest:
    """A caller's intent to purchase a quantity of a single SKU."""

    customer_id: str
    sku: str
    quantity: int
    unit_price: float

    def total(self) -> float:
        """Return the gross monetary value of this request."""
        return round(self.quantity * self.unit_price, 2)


@dataclass(frozen=True)
class OrderResult:
    """Outcome of a placement attempt, whether accepted or rejected."""

    accepted: bool
    order_id: str = ""
    total: float = 0.0
    reason: str = ""

    @classmethod
    def success(cls, order_id: str, total: float) -> "OrderResult":
        """Build a positive result carrying the persisted identifier."""
        return cls(accepted=True, order_id=order_id, total=total)

    @classmethod
    def rejected(cls, reason: str) -> "OrderResult":
        """Build a negative result carrying the rejection reason."""
        return cls(accepted=False, reason=reason)


class Order:
    """A confirmed order aggregate with immutable identity fields."""

    def __init__(self, order_id: str, customer_id: str, sku: str,
                 quantity: int, total: float) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self.sku = sku
        self.quantity = quantity
        self.total = total

    def as_record(self) -> dict:
        """Serialise this order into a plain persistence-friendly mapping."""
        return {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "sku": self.sku,
            "quantity": self.quantity,
            "total": self.total,
        }
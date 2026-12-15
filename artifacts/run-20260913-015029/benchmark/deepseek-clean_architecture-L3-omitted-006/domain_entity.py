"""Domain layer: entities and domain errors with no outward dependencies."""


class DomainError(Exception):
    """Raised when a domain invariant or rule is violated."""


class Order:
    """Domain entity representing a customer order."""

    def __init__(
        self,
        order_id: str,
        customer_id: str,
        sku: str,
        quantity: int,
    ) -> None:
        """Create an order and enforce its invariants."""
        if quantity <= 0:
            raise DomainError("quantity must be positive")
        self.order_id = order_id
        self.customer_id = customer_id
        self.sku = sku
        self.quantity = quantity
        self.status = "PLACED"

    def cancel(self) -> None:
        """Transition the order to the cancelled state."""
        if self.status == "CANCELLED":
            raise DomainError("order already cancelled")
        self.status = "CANCELLED"

    def __repr__(self) -> str:
        """Return a developer-friendly representation of the order."""
        return (
            f"Order(order_id={self.order_id!r}, customer_id={self.customer_id!r}, "
            f"sku={self.sku!r}, quantity={self.quantity!r}, status={self.status!r})"
        )
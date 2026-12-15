class DomainError(Exception):
    """Base class for all domain-level errors."""
    pass


class InvalidOrderError(DomainError):
    """Raised when an order violates a business invariant."""
    pass


class InsufficientStockError(DomainError):
    """Raised when the requested quantity exceeds available stock."""

    def __init__(self, product_id, requested, available):
        super().__init__(
            f"Insufficient stock for {product_id}: requested {requested}, available {available}"
        )
        self.product_id = product_id
        self.requested = requested
        self.available = available


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located in the repository."""
    pass


class InvalidTransitionError(DomainError):
    """Raised when an order status transition is not permitted."""
    pass
class DomainError(Exception):
    """Base class for all domain-layer errors."""
    pass


class ProductNotFoundError(DomainError):
    """Raised when a referenced product does not exist."""
    pass


class InsufficientStockError(DomainError):
    """Raised when there is not enough stock to satisfy an order item."""
    pass


class InvalidOrderError(DomainError):
    """Raised when an order violates a business invariant."""
    pass


class OrderNotFoundError(DomainError):
    """Raised when a requested order cannot be located."""
    pass


class InvalidOrderStateTransitionError(DomainError):
    """Raised when an order status transition is not permitted."""
    pass
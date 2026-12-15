class DomainError(Exception):
    """Base class for all domain-level errors."""
    pass


class EmptyOrderError(DomainError):
    """Raised when attempting to finalize an order with no items."""
    pass


class InvalidOrderStateError(DomainError):
    """Raised when an operation is invalid for the order's current state."""
    pass


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located in the repository."""
    pass


class CustomerNotFoundError(DomainError):
    """Raised when a customer cannot be located in the repository."""
    pass
class DomainError(Exception):
    """Base class for all domain-level errors."""


class EmptyOrderError(DomainError):
    """Raised when an operation requires a non-empty order but the order has no items."""


class InvalidOrderStateError(DomainError):
    """Raised when an order transition is invalid given its current lifecycle state."""


class CustomerNotFoundError(DomainError):
    """Raised when a referenced customer cannot be located."""


class OrderNotFoundError(DomainError):
    """Raised when a referenced order cannot be located."""
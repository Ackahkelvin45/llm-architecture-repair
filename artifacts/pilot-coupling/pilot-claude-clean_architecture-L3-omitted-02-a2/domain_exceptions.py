class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidOrderError(DomainError):
    """Raised when an order operation violates a business invariant."""


class EmptyOrderError(DomainError):
    """Raised when attempting to place an order that has no items."""


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located in the repository."""


class CustomerNotFoundError(DomainError):
    """Raised when a customer cannot be located in the repository."""
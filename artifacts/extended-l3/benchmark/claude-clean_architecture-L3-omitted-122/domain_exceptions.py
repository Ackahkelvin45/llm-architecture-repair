"""Domain-level exceptions for the order placement feature."""


class DomainError(Exception):
    """Base class for all domain-specific errors."""
    pass


class InvalidOrderError(DomainError):
    """Raised when an order violates a domain invariant."""
    pass


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located by its identifier."""
    pass


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock to fulfill an order."""
    pass


class CustomerNotFoundError(DomainError):
    """Raised when a customer cannot be located by its identifier."""
    pass
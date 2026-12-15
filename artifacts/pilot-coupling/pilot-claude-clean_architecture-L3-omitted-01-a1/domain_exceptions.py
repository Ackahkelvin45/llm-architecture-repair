"""Domain-level exceptions used to signal business rule violations."""


class DomainError(Exception):
    """Base class for all domain-related errors."""


class InvalidOrderError(DomainError):
    """Raised when an order cannot be constructed due to invalid data."""


class InsufficientStockError(DomainError):
    """Raised when requested quantity exceeds available stock."""


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located by its identifier."""
"""Domain-level exception hierarchy shared across the application."""


class DomainError(Exception):
    """Base exception type for domain-related errors."""


class ValidationError(DomainError):
    """Raised when input data fails validation rules."""


class NotFoundError(DomainError):
    """Raised when a requested entity cannot be located."""


class InsufficientStockError(DomainError):
    """Raised when an order requests more stock than is available."""
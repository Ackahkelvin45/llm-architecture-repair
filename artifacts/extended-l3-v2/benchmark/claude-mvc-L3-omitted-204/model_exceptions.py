"""Domain-specific exception hierarchy used across the model layer."""


class DomainError(Exception):
    """Base class for all domain related errors."""


class ValidationError(DomainError):
    """Raised when input data fails validation rules."""


class UserNotFoundError(DomainError):
    """Raised when a requested user does not exist."""


class ProductNotFoundError(DomainError):
    """Raised when a requested product does not exist."""


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock for an order."""


class InsufficientFundsError(DomainError):
    """Raised when a user does not have enough balance to place an order."""
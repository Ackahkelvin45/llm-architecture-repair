"""Domain-level exception hierarchy used across the model layer."""


class MVCError(Exception):
    """Base class for all application specific errors."""


class ValidationError(MVCError):
    """Raised when incoming data fails business validation rules."""


class NotFoundError(MVCError):
    """Raised when a requested entity cannot be located in a repository."""


class InsufficientStockError(MVCError):
    """Raised when a product does not have enough stock to satisfy an order."""


class InsufficientFundsError(MVCError):
    """Raised when a user's balance cannot cover the cost of an order."""
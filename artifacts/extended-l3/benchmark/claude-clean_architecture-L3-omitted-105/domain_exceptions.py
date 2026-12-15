class DomainError(Exception):
    """Base class for all domain-level errors."""


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock to fulfill an order."""


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located in the repository."""


class InvalidOrderStateError(DomainError):
    """Raised when an operation is attempted on an order in an invalid state."""


class ProductNotFoundError(DomainError):
    """Raised when a referenced product does not exist."""
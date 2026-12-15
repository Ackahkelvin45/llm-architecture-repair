"""Domain-level exceptions for the order placement feature."""


class DomainError(Exception):
    """Base class for all domain errors."""


class ProductNotFoundError(DomainError):
    """Raised when a referenced product does not exist."""


class OrderNotFoundError(DomainError):
    """Raised when a referenced order does not exist."""


class OutOfStockError(DomainError):
    """Raised when a product does not have enough stock to satisfy a reservation."""


class InvalidOrderStateError(DomainError):
    """Raised when an operation is attempted on an order in an incompatible state."""


class InvalidOrderDataError(DomainError):
    """Raised when order creation data fails validation."""
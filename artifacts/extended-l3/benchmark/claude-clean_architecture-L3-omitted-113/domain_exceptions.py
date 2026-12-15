"""Domain-level exceptions for the order placement feature."""


class OrderDomainError(Exception):
    """Base exception for all order-domain related errors."""


class InsufficientStockError(OrderDomainError):
    """Raised when the requested quantity exceeds the available stock."""


class InvalidOrderStateError(OrderDomainError):
    """Raised when an operation is invalid given the order's current state."""


class ProductNotFoundError(OrderDomainError):
    """Raised when a referenced product cannot be located."""


class OrderNotFoundError(OrderDomainError):
    """Raised when a referenced order cannot be located."""
"""Domain-level exceptions used across the order placement feature."""


class DomainError(Exception):
    """Base class for all domain related errors."""


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock for an order."""


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located in the repository."""


class ProductNotFoundError(DomainError):
    """Raised when a referenced product does not exist."""


class PaymentFailedError(DomainError):
    """Raised when the payment gateway fails to process a charge."""
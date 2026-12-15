"""Domain-level exceptions representing business rule violations."""


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidOrderError(DomainError):
    """Raised when an order cannot be constructed or transitioned validly."""


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock to satisfy an order."""


class ProductNotFoundError(DomainError):
    """Raised when a requested product does not exist."""


class OrderNotFoundError(DomainError):
    """Raised when a requested order does not exist."""


class PaymentFailedError(DomainError):
    """Raised when a payment cannot be processed successfully."""
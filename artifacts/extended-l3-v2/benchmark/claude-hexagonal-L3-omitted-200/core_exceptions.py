"""Domain-level exceptions for the order placement feature."""


class DomainError(Exception):
    """Base class for all domain-related errors."""


class InsufficientStockError(DomainError):
    """Raised when there is not enough stock to fulfil an order line."""


class PaymentFailedError(DomainError):
    """Raised when a payment attempt is declined or fails."""


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located in the repository."""
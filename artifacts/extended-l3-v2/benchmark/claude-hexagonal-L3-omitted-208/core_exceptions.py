"""Domain-level exceptions used throughout the core business logic. Ports
and adapters translate these into their own external representations."""


class DomainError(Exception):
    """Base class for all domain-level errors raised by the core."""


class ProductNotFoundError(DomainError):
    """Raised when a requested product does not exist in the catalog."""


class CustomerNotFoundError(DomainError):
    """Raised when a requested customer does not exist."""


class InsufficientStockError(DomainError):
    """Raised when there is not enough stock to fulfill an order item."""


class PaymentFailedError(DomainError):
    """Raised when the payment for an order could not be processed."""
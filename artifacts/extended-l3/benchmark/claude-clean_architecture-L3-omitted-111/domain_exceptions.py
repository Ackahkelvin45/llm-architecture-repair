class DomainError(Exception):
    """Base class for all domain-level errors raised by business rule violations."""


class EmptyOrderError(DomainError):
    """Raised when an operation requires items but the order has none."""


class InvalidQuantityError(DomainError):
    """Raised when an order item is created with a non-positive quantity."""


class ProductNotFoundError(DomainError):
    """Raised when a requested product cannot be located in the catalog."""


class PaymentFailedError(DomainError):
    """Raised when a payment attempt is declined or otherwise fails."""
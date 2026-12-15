"""Domain-level exceptions.

These represent violations of business rules and are raised by
entities and domain services, independent of any framework.
"""


class DomainError(Exception):
    """Base class for all domain-related errors."""


class EmptyOrderError(DomainError):
    """Raised when an order is finalized without any items."""


class InvalidOrderStateError(DomainError):
    """Raised when an invalid state transition is attempted on an order."""


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located by its identifier."""


class CustomerNotFoundError(DomainError):
    """Raised when a customer cannot be located by its identifier."""


class PaymentFailedError(DomainError):
    """Raised when a payment charge attempt is rejected."""
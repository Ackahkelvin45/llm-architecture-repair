
class DomainError(Exception):
    """Base class for all domain-level errors raised by the core."""


class InvalidOrderError(DomainError):
    """Raised when an order request fails business validation rules."""


class OrderNotFoundError(DomainError):
    """Raised when a requested order cannot be located in the repository."""


class PaymentFailedError(DomainError):
    """Raised when the payment gateway rejects a charge attempt."""
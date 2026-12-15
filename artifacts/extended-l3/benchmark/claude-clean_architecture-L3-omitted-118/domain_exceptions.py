class DomainError(Exception):
    """Base class for all domain-level errors."""


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located in the repository."""


class CustomerNotFoundError(DomainError):
    """Raised when a customer cannot be located in the repository."""


class InvalidOrderStateError(DomainError):
    """Raised when an operation is attempted on an order in an invalid state."""


class PaymentFailedError(DomainError):
    """Raised when a payment attempt fails."""
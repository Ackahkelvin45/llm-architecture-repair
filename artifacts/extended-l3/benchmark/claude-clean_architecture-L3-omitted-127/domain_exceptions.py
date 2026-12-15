"""Domain-level exceptions for the ordering feature."""


class OrderDomainError(Exception):
    """Base class for all domain errors related to orders."""


class InvalidOrderStateError(OrderDomainError):
    """Raised when an operation is attempted on an order in an invalid state."""


class CustomerNotFoundError(OrderDomainError):
    """Raised when a referenced customer cannot be found."""


class OrderNotFoundError(OrderDomainError):
    """Raised when a referenced order cannot be found."""


class PaymentFailedError(OrderDomainError):
    """Raised when a payment attempt fails."""
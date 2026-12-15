"""Domain-level exceptions representing business rule violations."""


class OrderDomainError(Exception):
    """Base class for all order-related domain errors."""


class EmptyOrderError(OrderDomainError):
    """Raised when an operation requires a non-empty order."""


class InvalidOrderStateError(OrderDomainError):
    """Raised when an order transition is attempted from an invalid state."""


class OrderNotFoundError(OrderDomainError):
    """Raised when an order cannot be located by its identifier."""


class PaymentFailedError(OrderDomainError):
    """Raised when a payment attempt is declined or fails."""
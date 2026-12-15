"""Domain-level exceptions used across the hexagon's core."""


class OrderDomainError(Exception):
    """Base class for all order-related domain errors."""


class OrderNotFoundError(OrderDomainError):
    """Raised when an order cannot be located by its identifier."""


class InvalidOrderError(OrderDomainError):
    """Raised when an order violates a business invariant."""


class PaymentFailedError(OrderDomainError):
    """Raised when a payment charge could not be completed."""

class DomainException(Exception):
    """Base class for all domain-level errors raised within the order domain."""


class EmptyOrderException(DomainException):
    """Raised when an order is created or placed without any line items."""


class OrderNotFoundException(DomainException):
    """Raised when an order lookup fails to find a matching aggregate."""


class InvalidOrderStateException(DomainException):
    """Raised when an invalid state transition is attempted on an order."""
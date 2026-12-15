"""Domain level exceptions representing business rule violations."""


class DomainError(Exception):
    """Base class for all errors raised from within the domain layer."""


class ProductNotFoundError(DomainError):
    """Raised when a referenced product does not exist."""


class CustomerNotFoundError(DomainError):
    """Raised when a referenced customer does not exist."""


class InsufficientStockError(DomainError):
    """Raised when an order requests more units than are available."""


class InvalidOrderError(DomainError):
    """Raised when an order fails structural/business validation."""
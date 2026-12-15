class DomainError(Exception):
    """Base class for all domain-level errors raised by the order domain."""
    pass


class InvalidOrderError(DomainError):
    """Raised when an operation would violate an Order's invariants."""
    pass


class OrderNotFoundError(DomainError):
    """Raised when a requested order cannot be located in the repository."""
    pass


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock to fulfil a request."""
    pass
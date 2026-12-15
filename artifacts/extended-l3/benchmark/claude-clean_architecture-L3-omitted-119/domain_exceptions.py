class DomainError(Exception):
    """Base class for all domain-level errors."""
    pass


class InvalidOrderError(DomainError):
    """Raised when an order violates a domain invariant (e.g. bad quantity, empty items)."""
    pass


class InsufficientStockError(DomainError):
    """Raised when there is not enough stock to fulfill an order item."""
    pass
"""Domain-level exceptions representing business rule violations."""


class DomainError(Exception):
    """Base class for all domain errors."""


class EmptyOrderError(DomainError):
    """Raised when attempting to confirm or persist an order without items."""


class InvalidOrderStateError(DomainError):
    """Raised when an operation is attempted in an incompatible order state."""


class OrderNotFoundError(DomainError):
    """Raised when a requested order does not exist in the repository."""


class CustomerNotFoundError(DomainError):
    """Raised when a requested customer does not exist in the repository."""


class InvalidOrderItemError(DomainError):
    """Raised when an order item fails validation (e.g. non-positive quantity)."""
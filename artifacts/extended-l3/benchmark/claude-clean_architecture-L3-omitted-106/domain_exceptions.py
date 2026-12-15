class DomainError(Exception):
    """Base class for all domain-level errors."""


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock to fulfil an order."""


class InvalidOrderStateError(DomainError):
    """Raised when an operation is attempted on an order in an invalid state."""


class EntityNotFoundError(DomainError):
    """Raised when a requested entity cannot be located."""
"""Domain layer exceptions.

These exceptions represent violations of business rules and invariants.
They must not depend on any other layer.
"""


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock to satisfy an order."""

    def __init__(self, product_id: str, requested: int, available: int):
        self.product_id = product_id
        self.requested = requested
        self.available = available
        super().__init__(
            f"Insufficient stock for product '{product_id}': "
            f"requested {requested}, available {available}"
        )


class InvalidOrderError(DomainError):
    """Raised when an order violates a business invariant (e.g. empty, negative qty)."""


class OrderNotFoundError(DomainError):
    """Raised when an order cannot be located by its identifier."""


class ProductNotFoundError(DomainError):
    """Raised when a product cannot be located by its identifier."""


class InvalidOrderStateError(DomainError):
    """Raised when an operation is attempted on an order in an incompatible state."""
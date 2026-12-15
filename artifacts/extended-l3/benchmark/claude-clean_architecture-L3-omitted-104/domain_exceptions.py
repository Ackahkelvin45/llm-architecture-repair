class DomainError(Exception):
    """Base class for all domain-level errors raised by the order-placement domain."""
    pass


class ProductNotFoundError(DomainError):
    """Raised when a referenced product does not exist in the catalogue."""

    def __init__(self, product_id):
        super().__init__(f"Product '{product_id}' not found")
        self.product_id = product_id


class InsufficientStockError(DomainError):
    """Raised when there is not enough stock to satisfy an order line."""

    def __init__(self, product_id, requested, available):
        super().__init__(
            f"Insufficient stock for product '{product_id}': "
            f"requested {requested}, available {available}"
        )
        self.product_id = product_id
        self.requested = requested
        self.available = available


class InvalidOrderError(DomainError):
    """Raised when an order fails a domain validation rule (e.g. empty item list)."""
    pass
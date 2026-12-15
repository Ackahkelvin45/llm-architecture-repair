"""Domain-level exceptions representing business rule violations."""


class DomainError(Exception):
    """Base class for all domain-related errors."""


class ProductNotFoundError(DomainError):
    """Raised when a referenced product does not exist in the catalog."""

    def __init__(self, product_id: str):
        super().__init__(f"Product '{product_id}' not found")
        self.product_id = product_id


class InsufficientStockError(DomainError):
    """Raised when the requested quantity exceeds available stock."""

    def __init__(self, product_id: str, requested: int, available: int):
        super().__init__(
            f"Insufficient stock for '{product_id}': "
            f"requested {requested}, available {available}"
        )
        self.product_id = product_id
        self.requested = requested
        self.available = available


class OrderNotFoundError(DomainError):
    """Raised when a referenced order does not exist."""

    def __init__(self, order_id: str):
        super().__init__(f"Order '{order_id}' not found")
        self.order_id = order_id


class InvalidOrderStateError(DomainError):
    """Raised when an operation is invalid for the order's current state."""

    def __init__(self, order_id: str, current_state: str, action: str):
        super().__init__(
            f"Cannot {action} order '{order_id}' while in state '{current_state}'"
        )
        self.order_id = order_id
        self.current_state = current_state
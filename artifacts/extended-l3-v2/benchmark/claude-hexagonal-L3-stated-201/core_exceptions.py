
class OrderValidationError(Exception):
    """Raised when incoming order data violates domain validation rules."""
    pass


class OrderNotFoundError(Exception):
    """Raised when a requested order cannot be located by the repository."""
    pass
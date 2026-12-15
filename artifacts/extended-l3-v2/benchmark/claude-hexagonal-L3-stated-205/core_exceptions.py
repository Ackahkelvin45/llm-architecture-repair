"""Domain-level exceptions for the order placement feature (core layer)."""


class OrderValidationError(Exception):
    """Raised when an order fails business rule validation.

    Used exclusively by core services to signal domain rule violations.
    """
    pass


class OrderNotFoundError(Exception):
    """Raised when a requested order cannot be located in storage."""
    pass
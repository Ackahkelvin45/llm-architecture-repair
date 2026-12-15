"""Core module defining domain-level exceptions used across the application."""


class OrderValidationError(Exception):
    """
    Raised when order placement input data fails domain validation rules.
    """
    pass


class PaymentDeclinedError(Exception):
    """
    Raised when a payment attempt for an order cannot be completed successfully.
    """
    pass
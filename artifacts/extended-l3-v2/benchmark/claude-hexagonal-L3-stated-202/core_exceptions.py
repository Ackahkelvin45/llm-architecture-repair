"""Domain-level exceptions for the order placement feature (core layer)."""


class InvalidOrderError(Exception):
    """Raised when an order fails to satisfy basic domain validation rules."""


class PaymentDeclinedError(Exception):
    """Raised when a payment gateway refuses to authorize a charge."""
class OrderValidationError(Exception):
    """Raised when an incoming order request fails validation rules."""


class PaymentDeclinedError(Exception):
    """Raised when the external payment gateway declines a requested charge."""
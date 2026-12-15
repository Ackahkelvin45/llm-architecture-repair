class ApplicationError(Exception):
    """Base class for all application-level errors raised by the model layer."""


class ValidationError(ApplicationError):
    """Raised when input data fails validation rules."""


class NotFoundError(ApplicationError):
    """Raised when a requested entity cannot be found in a repository."""


class InsufficientStockError(ApplicationError):
    """Raised when an order requests more stock of a product than is available."""
"""Domain-level exceptions for the user registration feature."""


class ValidationError(Exception):
    """Raised when input data fails business validation rules."""
    pass


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username/email that already exists."""
    pass


class UserNotFoundError(Exception):
    """Raised when a requested user cannot be located in the repository."""
    pass


class AuthenticationError(Exception):
    """Raised when login credentials do not match a stored user."""
    pass
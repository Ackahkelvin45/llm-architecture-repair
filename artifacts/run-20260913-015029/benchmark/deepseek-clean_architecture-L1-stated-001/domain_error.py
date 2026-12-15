"""Domain-level error types, defined with no outward dependencies."""


class RegistrationError(ValueError):
    """Raised when registration input violates a business rule."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message
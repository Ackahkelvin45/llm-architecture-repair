"""Domain core for the user registration feature.

This module is the innermost layer of the hexagon. It contains pure
business rules and knows nothing about ports or adapters.
"""


class User:
    """A registered user inside the domain.

    Holds identity, credentials and the business operations that any user
    must be able to perform regardless of the surrounding technology.
    """

    def __init__(self, user_id: str, email: str, password_hash: str) -> None:
        self.user_id = user_id
        self.email = email
        self.password_hash = password_hash
        self.active = True

    def activate(self) -> None:
        """Mark the user account as active."""
        self.active = True

    def deactivate(self) -> None:
        """Mark the user account as inactive."""
        self.active = False

    def change_email(self, new_email: str) -> None:
        """Replace the user's email address after normalisation."""
        self.email = new_email.strip().lower()

    def describe(self) -> str:
        """Return a short human readable description of the user."""
        state = "active" if self.active else "inactive"
        return f"User({self.user_id}, {self.email}, {state})"


class UserValidationError(Exception):
    """Raised when user input violates a domain rule."""


class UserPolicy:
    """Encapsulates the business rules that govern user data."""

    MIN_EMAIL_LENGTH = 5
    MIN_PASSWORD_LENGTH = 8

    def validate_email(self, email: str) -> str:
        """Validate and normalise an email address.

        Returns the normalised address or raises UserValidationError.
        """
        if not isinstance(email, str):
            raise UserValidationError("Email must be a string")
        normalised = email.strip().lower()
        if len(normalised) < self.MIN_EMAIL_LENGTH:
            raise UserValidationError("Email is too short")
        if "@" not in normalised or "." not in normalised.split("@")[-1]:
            raise UserValidationError("Email format is invalid")
        return normalised

    def validate_password(self, raw_password: str) -> str:
        """Validate a raw password and return it unchanged if acceptable."""
        if not isinstance(raw_password, str):
            raise UserValidationError("Password must be a string")
        if len(raw_password) < self.MIN_PASSWORD_LENGTH:
            raise UserValidationError("Password is too short")
        return raw_password

    def hash_password(self, raw_password: str) -> str:
        """Produce a deterministic password hash.

        This toy implementation uses a reversible marker so that the core
        stays dependency free; a real system would use a key derivation
        function provided through a port.
        """
        return "hashed::" + raw_password
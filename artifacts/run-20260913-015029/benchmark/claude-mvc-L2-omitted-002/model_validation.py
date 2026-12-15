"""Domain-level validation utilities for the user registration feature."""


class ValidationError(Exception):
    """Raised when a piece of user-submitted data fails validation rules."""
    pass


class UserValidator:
    """Encapsulates validation rules for user registration data.

    This class belongs to the Model layer: it enforces invariants on the
    data before it is allowed to become part of the domain state.
    """

    MIN_USERNAME_LEN = 3
    MIN_PASSWORD_LEN = 6

    @staticmethod
    def validate_username(username: str) -> None:
        if not isinstance(username, str) or len(username) < UserValidator.MIN_USERNAME_LEN:
            raise ValidationError(
                f"Username must be a string of at least {UserValidator.MIN_USERNAME_LEN} characters."
            )

    @staticmethod
    def validate_email(email: str) -> None:
        if not isinstance(email, str) or "@" not in email or "." not in email.split("@")[-1]:
            raise ValidationError("Email address is not valid.")

    @staticmethod
    def validate_password(password: str) -> None:
        if not isinstance(password, str) or len(password) < UserValidator.MIN_PASSWORD_LEN:
            raise ValidationError(
                f"Password must be at least {UserValidator.MIN_PASSWORD_LEN} characters long."
            )

    @classmethod
    def validate_all(cls, username: str, email: str, password: str) -> None:
        cls.validate_username(username)
        cls.validate_email(email)
        cls.validate_password(password)
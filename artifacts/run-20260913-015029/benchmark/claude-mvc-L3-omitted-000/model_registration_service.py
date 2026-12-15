"""Business logic layer for user registration.

Contains the `RegistrationService`, which enforces validation rules
and coordinates persistence through `UserRepository`. Controllers
should depend on this service rather than talking to the repository
directly.
"""

import re

from model_user import UserRepository, UserAlreadyExistsError, User

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationError(Exception):
    """Raised when supplied registration data fails validation rules."""
    pass


class RegistrationService:
    """Encapsulates the business rules for registering new users.

    This is the single place where validation, password hashing and
    persistence orchestration occur, keeping controllers and views
    free of business logic.
    """

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository=None):
        self._repository = repository if repository is not None else UserRepository()

    def register_user(self, username, email, password):
        """Validate input and register a new user.

        Args:
            username (str): Desired username.
            email (str): User's email address.
            password (str): Plaintext password (never stored as-is).

        Returns:
            User: the newly created user entity.

        Raises:
            ValidationError: if any field fails validation.
            UserAlreadyExistsError: if the username is already registered.
        """
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        password_hash = User.hash_password(password)
        return self._repository.add_user(username, email, password_hash)

    def get_user(self, username):
        """Return a user by username, or None if not found."""
        return self._repository.get_by_username(username)

    def list_users(self):
        """Return all currently registered users."""
        return self._repository.all_users()

    def _validate_username(self, username):
        if not username or not username.strip():
            raise ValidationError("Username must not be empty.")
        if len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long.")

    def _validate_email(self, email):
        if not email or not _EMAIL_PATTERN.match(email):
            raise ValidationError(f"'{email}' is not a valid email address.")

    def _validate_password(self, password):
        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            raise ValidationError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long."
            )
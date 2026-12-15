"""
Model layer: business logic for user registration.

This module contains the RegistrationService which encapsulates all
domain rules (validation, duplicate checks, password hashing) and
coordinates persistence through the UserRepository.
"""

import re

from model_user import User, UserRepository


class ValidationError(Exception):
    """Raised when submitted registration data violates a business rule."""


class RegistrationService:
    """Holds the business logic required to register new users."""

    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    _MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository: UserRepository = None):
        self._repository = repository or UserRepository()

    def register_user(self, username: str, email: str, password: str) -> User:
        """
        Validate input and create a new user.

        Raises ValidationError if any business rule is violated.
        """
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        if self._repository.username_exists(username):
            raise ValidationError(f"Username '{username}' is already taken.")
        if self._repository.email_exists(email):
            raise ValidationError(f"Email '{email}' is already registered.")

        password_hash = User.hash_password(password)
        return self._repository.add_user(username, email, password_hash)

    def authenticate(self, username: str, password: str) -> bool:
        """Return True if the given credentials match a stored user."""
        user = self._repository.find_by_username(username)
        if not user:
            return False
        return user.password_hash == User.hash_password(password)

    def _validate_username(self, username: str):
        if not username or len(username.strip()) < 3:
            raise ValidationError("Username must be at least 3 characters long.")

    def _validate_email(self, email: str):
        if not email or not self._EMAIL_PATTERN.match(email):
            raise ValidationError("Email address is not valid.")

    def _validate_password(self, password: str):
        if not password or len(password) < self._MIN_PASSWORD_LENGTH:
            raise ValidationError(
                f"Password must be at least {self._MIN_PASSWORD_LENGTH} characters long."
            )
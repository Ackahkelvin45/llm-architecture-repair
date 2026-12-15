"""Domain/application service layer holding the core business logic for
user registration. This module MUST NOT import controller or view modules.
"""

import hashlib

from model_entities import (
    User,
    UserRepository,
    UserValidationError,
    DuplicateUserError,
    is_valid_email,
)


class UserRegistrationService:
    """Business logic service responsible for registering new users.

    This is the canonical 'Service' class that owns validation rules,
    duplicate checks, and password hashing policy for the feature.
    """

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository: UserRepository = None):
        self.repository = repository or UserRepository()

    def register(self, username: str, email: str, password: str) -> User:
        """Validate input, enforce business rules, and persist a new User.

        Raises UserValidationError or DuplicateUserError on failure.
        """
        self._validate_input(username, email, password)

        if self.repository.find_by_username(username) is not None:
            raise DuplicateUserError(f"Username '{username}' is already taken.")
        if self.repository.find_by_email(email) is not None:
            raise DuplicateUserError(f"Email '{email}' is already registered.")

        password_hash = self._hash_password(password)
        user = User(username=username, email=email, password_hash=password_hash)
        return self.repository.save(user)

    def list_users(self):
        """Return all registered users."""
        return self.repository.all()

    def _validate_input(self, username: str, email: str, password: str):
        if not username or len(username.strip()) < 3:
            raise UserValidationError("Username must be at least 3 characters.")
        if not is_valid_email(email):
            raise UserValidationError(f"'{email}' is not a valid email address.")
        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            raise UserValidationError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters."
            )

    @staticmethod
    def _hash_password(password: str) -> str:
        """Hash a plaintext password using SHA-256 (demo purposes only)."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
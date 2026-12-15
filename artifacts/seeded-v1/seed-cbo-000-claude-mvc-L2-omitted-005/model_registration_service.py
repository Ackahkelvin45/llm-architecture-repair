"""Model layer: business logic for the user registration use case."""

import hashlib

from model_user import UserRepository, is_valid_email


class RegistrationError(Exception):
    """Raised when a registration request violates business rules."""


class RegistrationService:
    """Encapsulates the business rules required to register a new user."""

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository=None):
        self._repository = repository or UserRepository()

    def register_user(self, username, email, password):
        """Validate input, enforce uniqueness, and persist a new user.

        Returns the created User on success or raises RegistrationError.
        """
        username = (username or "").strip()
        email = (email or "").strip()

        if not username:
            raise RegistrationError("Username must not be empty.")

        if not email or not is_valid_email(email):
            raise RegistrationError("A valid email address is required.")

        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            raise RegistrationError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long."
            )

        if self._repository.exists_username(username):
            raise RegistrationError(f"Username '{username}' is already taken.")

        if self._repository.exists_email(email):
            raise RegistrationError(f"Email '{email}' is already registered.")

        password_hash = self._hash_password(password)
        user = self._repository.save(username, email, password_hash)
        return user

    def get_user(self, user_id):
        """Retrieve a previously registered user by id."""
        return self._repository.find_by_id(user_id)

    @staticmethod
    def _hash_password(password):
        """Hash a plaintext password using SHA-256 (demo purposes only)."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
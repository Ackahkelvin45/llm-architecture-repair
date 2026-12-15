"""Business logic layer for user registration."""

import hashlib

from model_user import User, UserValidationError
from model_repository import UserRepository


class UserRegistrationService:
    """Encapsulates the business rules for registering new users.

    This class validates input, enforces uniqueness constraints,
    hashes passwords, and coordinates persistence through the
    UserRepository. Controllers should depend on this class rather
    than manipulating the repository directly.
    """

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository=None):
        self._repository = repository or UserRepository()

    def register_user(self, username, email, password):
        """Validate input and register a new user.

        Raises UserValidationError on any validation failure.
        Returns the newly created User on success.
        """
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        if self._repository.exists_username(username):
            raise UserValidationError(f"Username '{username}' is already taken.")
        if self._repository.exists_email(email):
            raise UserValidationError(f"Email '{email}' is already registered.")

        password_hash = self._hash_password(password)
        user = self._repository.add(username, email, password_hash)
        return user

    def get_user(self, user_id):
        """Retrieve a user by id, or None if not found."""
        return self._repository.get_by_id(user_id)

    def _validate_username(self, username):
        if not username or len(username) < 3:
            raise UserValidationError("Username must be at least 3 characters long.")

    def _validate_email(self, email):
        if not User.is_valid_email(email):
            raise UserValidationError(f"Email '{email}' is not a valid address.")

    def _validate_password(self, password):
        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            raise UserValidationError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long."
            )

    @staticmethod
    def _hash_password(password):
        """Return a simple SHA-256 hash of the password (demo purposes only)."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
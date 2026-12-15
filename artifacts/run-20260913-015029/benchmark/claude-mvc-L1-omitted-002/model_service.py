"""Model layer: contains the UserService, which encapsulates all
business rules related to user registration. This is the 'business
logic' component of the model layer."""

import hashlib

from model_user import UserRepository


class UserRegistrationError(Exception):
    """Raised when a user registration attempt violates business rules."""
    pass


class UserService:
    """Encapsulates business logic for registering and retrieving users.

    This class is the core business-logic holder of the model layer,
    coordinating validation rules with persistence via UserRepository.
    """

    def __init__(self, repository=None):
        self.repository = repository or UserRepository()

    def _hash_password(self, password):
        """Return a simple SHA-256 hash of the given password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username, email, password):
        """Validate input and register a new user.

        Raises UserRegistrationError if validation fails.
        """
        if not username or not email or not password:
            raise UserRegistrationError("All fields are required.")
        if len(password) < 6:
            raise UserRegistrationError(
                "Password must be at least 6 characters long."
            )
        if self.repository.find_by_username(username):
            raise UserRegistrationError(
                f"Username '{username}' is already taken."
            )
        if self.repository.find_by_email(email):
            raise UserRegistrationError(
                f"Email '{email}' is already registered."
            )

        password_hash = self._hash_password(password)
        user = self.repository.add(username, email, password_hash)
        return user

    def list_users(self):
        """Return all registered users."""
        return self.repository.all()
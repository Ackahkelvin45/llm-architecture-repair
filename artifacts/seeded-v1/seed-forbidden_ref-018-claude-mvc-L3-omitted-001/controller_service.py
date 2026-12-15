"""Controller-layer business logic for user registration."""

import re

from model_user import User, UserValidationError
from model_repository import UserRepository


class UserRegistrationService:
    """Encapsulates the business rules required to register a new user.

    This is the 'Service' class holding the core application logic: it
    validates input, checks uniqueness constraints, hashes passwords,
    and persists the resulting User via the repository.
    """

    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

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

        if self._repository.username_exists(username):
            raise UserValidationError(f"Username '{username}' is already taken.")

        password_hash = User.hash_password(password)
        user = self._repository.add_user(username, email, password_hash)
        return user

    def _validate_username(self, username):
        if not username or len(username) < 3:
            raise UserValidationError("Username must be at least 3 characters long.")

    def _validate_email(self, email):
        if not email or not self.EMAIL_PATTERN.match(email):
            raise UserValidationError("Email address is not valid.")

    def _validate_password(self, password):
        if not password or len(password) < 6:
            raise UserValidationError("Password must be at least 6 characters long.")

    def get_repository(self):
        """Expose the underlying repository (useful for controllers/tests)."""
        return self._repository
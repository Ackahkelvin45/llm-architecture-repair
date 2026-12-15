"""Model layer: business logic for the user registration feature."""
import hashlib

from model_repository import UserRepository


class ValidationError(Exception):
    """Raised when registration input data fails validation rules."""


class DuplicateUserError(Exception):
    """Raised when the requested username or email already exists."""


class RegistrationService:
    """Holds the core business rules required to register a new user.

    This is the single source of truth for registration logic; it is
    reused by any controller that needs to register users.
    """

    def __init__(self, repository=None):
        self.repository = repository or UserRepository()

    def _hash_password(self, password):
        """Produce a deterministic hash for the given plaintext password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username, email, password):
        """Validate input, enforce uniqueness, and persist a new user.

        Raises ValidationError or DuplicateUserError on failure.
        Returns the created User instance on success.
        """
        if not username or len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long.")
        if not email or "@" not in email:
            raise ValidationError("A valid email address is required.")
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")

        if self.repository.exists_username(username):
            raise DuplicateUserError(f"Username '{username}' is already taken.")
        if self.repository.exists_email(email):
            raise DuplicateUserError(f"Email '{email}' is already registered.")

        password_hash = self._hash_password(password)
        user = self.repository.add(username, email, password_hash)
        return user
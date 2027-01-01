"""Model layer: business logic for registering and retrieving users."""
import hashlib

from model_user import UserRepository


class ValidationError(Exception):
    """Raised when registration input data fails validation rules."""
    pass


class DuplicateUserError(Exception):
    """Raised when attempting to register a user whose email already exists."""
    pass


class UserRegistrationService:
    """Encapsulates the business rules governing user registration."""

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def _validate(self, username, email, password):
        """Apply domain validation rules, raising ValidationError on failure."""
        if not username or len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long.")
        if "@" not in email or "." not in email:
            raise ValidationError("Email address is not valid.")
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")

    def _hash_password(self, password):
        """Produce a deterministic hash of the plaintext password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username, email, password):
        """Validate input, enforce uniqueness, and persist a new user."""
        self._validate(username, email, password)
        if self._repository.exists_by_email(email):
            raise DuplicateUserError(f"Email '{email}' is already registered.")
        password_hash = self._hash_password(password)
        return self._repository.add(username, email, password_hash)

    def get_user(self, user_id):
        """Fetch a user by id, returning None if absent."""
        return self._repository.get_by_id(user_id)

    def list_users(self):
        """Return all registered users."""
        return self._repository.all()
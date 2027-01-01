"""Model layer: domain entities, repository, and business logic (Service)."""

import re


class User:
    """Represents a registered user in the system."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a plain dict representation of the user (no password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class UserRepository:
    """In-memory persistence layer for User entities."""

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}
        self._next_id = 1

    def exists_by_username(self, username):
        """Check whether a username is already taken."""
        return username in self._users_by_username

    def save(self, username, email, password_hash):
        """Persist a new user and return the created User instance."""
        user_id = self._next_id
        self._next_id += 1
        user = User(user_id, username, email, password_hash)
        self._users_by_id[user_id] = user
        self._users_by_username[username] = user
        return user

    def find_by_username(self, username):
        """Retrieve a user by username, or None if not found."""
        return self._users_by_username.get(username)

    def find_by_id(self, user_id):
        """Retrieve a user by id, or None if not found."""
        return self._users_by_id.get(user_id)


class ValidationError(Exception):
    """Raised when registration input fails validation."""


class DuplicateUserError(Exception):
    """Raised when attempting to register an already existing username."""


class UserRegistrationService:
    """Business logic for registering new users."""

    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, repository):
        self._repository = repository

    def register(self, username, email, password):
        """Validate input, enforce uniqueness, and create a new user.

        Returns the created User on success.
        Raises ValidationError or DuplicateUserError on failure.
        """
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        if self._repository.exists_by_username(username):
            raise DuplicateUserError(f"Username '{username}' is already taken")

        password_hash = self._hash_password(password)
        return self._repository.save(username, email, password_hash)

    def _validate_username(self, username):
        if not username or len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long")

    def _validate_email(self, email):
        if not email or not self._EMAIL_PATTERN.match(email):
            raise ValidationError("Email address is invalid")

    def _validate_password(self, password):
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long")

    def _hash_password(self, password):
        # Simplified hash for demonstration purposes (not cryptographically secure).
        return "".join(str(ord(ch)) for ch in password)
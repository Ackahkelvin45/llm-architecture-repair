"""Model layer: domain entities, persistence, and core business logic."""

import hashlib
import re


class InvalidUserDataError(Exception):
    """Raised when supplied user data fails validation rules."""


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""


class User:
    """Represents a registered user entity."""

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a plain dict representation of the user (no secrets)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class UserRepository:
    """In-memory storage for User entities, keyed by username."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def exists(self, username):
        """Return True if a user with the given username is stored."""
        return username in self._users

    def add_user(self, username, email, password_hash):
        """Create, store, and return a new User instance."""
        if self.exists(username):
            raise UserAlreadyExistsError(f"Username '{username}' is already taken")
        user = User(self._next_id, username, email, password_hash)
        self._users[username] = user
        self._next_id += 1
        return user

    def find_by_username(self, username):
        """Return the User with the given username, or None."""
        return self._users.get(username)

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._users.values())


class UserRegistrationService:
    """Business logic for validating and registering new users."""

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository):
        self._repository = repository

    def _validate(self, username, email, password):
        if not username or len(username.strip()) < 3:
            raise InvalidUserDataError("Username must be at least 3 characters long")
        if not User._EMAIL_RE.match(email or ""):
            raise InvalidUserDataError("Email address is not valid")
        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            raise InvalidUserDataError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long"
            )

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username, email, password):
        """Validate input, ensure uniqueness, and persist a new user.

        Returns the created User on success. Raises InvalidUserDataError
        or UserAlreadyExistsError on failure.
        """
        self._validate(username, email, password)
        if self._repository.exists(username):
            raise UserAlreadyExistsError(f"Username '{username}' is already taken")
        password_hash = self._hash_password(password)
        return self._repository.add_user(username, email, password_hash)
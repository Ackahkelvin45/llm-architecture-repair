"""Model layer: domain entities, persistence, and business logic for user registration."""

import re
import hashlib


class User:
    """Represents a registered user in the system."""

    def __init__(self, username, email, password_hash):
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a plain dict representation of the user (no sensitive data)."""
        return {"username": self.username, "email": self.email}


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""
    pass


class InvalidUserDataError(Exception):
    """Raised when submitted registration data fails validation."""
    pass


class UserRepository:
    """Abstract repository interface for user persistence."""

    def get_by_username(self, username):
        """Return a User by username or None if not found."""
        raise NotImplementedError

    def save(self, user):
        """Persist a User instance."""
        raise NotImplementedError


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of UserRepository, backed by a dict."""

    def __init__(self):
        self._users = {}

    def get_by_username(self, username):
        """Return a User by username or None if not found."""
        return self._users.get(username)

    def save(self, user):
        """Persist a User instance into the in-memory store."""
        self._users[user.username] = user


class UserRegistrationService:
    """Business logic service that handles the user registration workflow."""

    USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_]{3,20}$")
    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, repository):
        self._repository = repository

    def register(self, username, email, password):
        """
        Validate input, ensure uniqueness, hash the password, persist the
        new user, and return the created User instance.
        """
        self._validate(username, email, password)

        if self._repository.get_by_username(username) is not None:
            raise UserAlreadyExistsError(
                "Username '{}' is already taken".format(username)
            )

        password_hash = self._hash_password(password)
        user = User(username=username, email=email, password_hash=password_hash)
        self._repository.save(user)
        return user

    def _validate(self, username, email, password):
        """Validate registration fields, raising InvalidUserDataError on failure."""
        if not username or not self.USERNAME_PATTERN.match(username):
            raise InvalidUserDataError(
                "Username must be 3-20 alphanumeric/underscore characters"
            )
        if not email or not self.EMAIL_PATTERN.match(email):
            raise InvalidUserDataError("Email format is invalid")
        if not password or len(password) < 8:
            raise InvalidUserDataError("Password must be at least 8 characters")

    @staticmethod
    def _hash_password(password):
        """Hash a password using SHA-256 (demo-level, not production-grade)."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
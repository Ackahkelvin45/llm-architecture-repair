"""Model layer: domain entities, repository and business-logic service
for the user registration feature.
"""

import re
import hashlib
import itertools


class ValidationError(Exception):
    """Raised when user-submitted registration data fails validation."""


class DuplicateUserError(Exception):
    """Raised when attempting to register a username that already exists."""


class User:
    """Domain entity representing a registered user."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a plain-data representation of the user (no password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class UserRepository:
    """In-memory persistence store for User entities."""

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}
        self._id_counter = itertools.count(1)

    def exists_by_username(self, username):
        """Return True if a user with the given username is stored."""
        return username in self._users_by_username

    def add(self, username, email, password_hash):
        """Create and persist a new User, returning the stored instance."""
        user_id = next(self._id_counter)
        user = User(user_id, username, email, password_hash)
        self._users_by_id[user_id] = user
        self._users_by_username[username] = user
        return user

    def get_by_username(self, username):
        """Retrieve a user by username, or None if not found."""
        return self._users_by_username.get(username)

    def get_by_id(self, user_id):
        """Retrieve a user by id, or None if not found."""
        return self._users_by_id.get(user_id)


class UserRegistrationService:
    """Business-logic service orchestrating validation, hashing and
    persistence for the user registration use case.
    """

    USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]{3,20}$")
    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, repository):
        self._repository = repository

    def register(self, username, email, password):
        """Validate input, ensure uniqueness, hash the password and
        persist a new user. Returns the created User on success.

        Raises ValidationError or DuplicateUserError on failure.
        """
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        if self._repository.exists_by_username(username):
            raise DuplicateUserError(f"Username '{username}' is already taken")

        password_hash = self._hash_password(password)
        user = self._repository.add(username, email, password_hash)
        return user

    def _validate_username(self, username):
        if not username or not self.USERNAME_PATTERN.match(username):
            raise ValidationError(
                "Username must be 3-20 characters of letters, digits or underscore"
            )

    def _validate_email(self, email):
        if not email or not self.EMAIL_PATTERN.match(email):
            raise ValidationError("Email address is not valid")

    def _validate_password(self, password):
        if not password or len(password) < 8:
            raise ValidationError("Password must be at least 8 characters long")

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
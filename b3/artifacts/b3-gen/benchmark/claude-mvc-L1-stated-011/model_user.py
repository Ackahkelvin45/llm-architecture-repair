"""Model layer: domain entities, repository and business logic services.

This module MUST NOT import controller or view modules.
"""

import re


class User:
    """Domain entity representing a registered user."""

    def __init__(self, user_id, username, email):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username/email that already exists."""


class InvalidUserDataError(Exception):
    """Raised when supplied registration data fails validation."""


class UserRepository:
    """In-memory storage for User entities, acting as a persistence gateway."""

    def __init__(self):
        self._users_by_username = {}
        self._next_id = 1

    def exists(self, username, email):
        """Check whether a user with given username or email already exists."""
        for user in self._users_by_username.values():
            if user.username == username or user.email == email:
                return True
        return False

    def save(self, username, email):
        """Persist a new user and return the created entity."""
        user = User(self._next_id, username, email)
        self._users_by_username[username] = user
        self._next_id += 1
        return user

    def find_by_username(self, username):
        """Retrieve a user by username, or None if not found."""
        return self._users_by_username.get(username)

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._users_by_username.values())


class UserRegistrationService:
    """Business logic service responsible for validating and registering users."""

    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, username, email):
        """Validate input, ensure uniqueness, and persist a new user.

        Returns the created User entity.
        Raises InvalidUserDataError or UserAlreadyExistsError on failure.
        """
        self._validate(username, email)

        if self._repository.exists(username, email):
            raise UserAlreadyExistsError(
                f"A user with username {username!r} or email {email!r} already exists."
            )

        return self._repository.save(username, email)

    def _validate(self, username, email):
        """Internal helper performing field-level validation."""
        if not username or len(username.strip()) < 3:
            raise InvalidUserDataError("Username must be at least 3 characters long.")
        if not email or not self.EMAIL_PATTERN.match(email):
            raise InvalidUserDataError("Email address is not valid.")

    def get_all_users(self):
        """Return all registered users via the repository."""
        return self._repository.all_users()
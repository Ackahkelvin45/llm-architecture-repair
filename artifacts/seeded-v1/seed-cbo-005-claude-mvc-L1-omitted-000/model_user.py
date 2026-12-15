"""Model layer: entities, repository and business-logic service for users."""

import hashlib
import re

from model_exceptions import (
    ValidationError,
    UserAlreadyExistsError,
    UserNotFoundError,
    AuthenticationError,
)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class User:
    """Represents a registered user entity (the M in MVC)."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a plain-dict representation without sensitive data."""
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
        self._next_id = 1

    def add(self, username, email, password_hash):
        """Create and persist a new User, returning it."""
        user = User(self._next_id, username, email, password_hash)
        self._users_by_id[user.user_id] = user
        self._users_by_username[username] = user
        self._next_id += 1
        return user

    def get_by_id(self, user_id):
        """Fetch a user by numeric id or return None."""
        return self._users_by_id.get(user_id)

    def get_by_username(self, username):
        """Fetch a user by username or return None."""
        return self._users_by_username.get(username)

    def exists(self, username, email):
        """Check whether a username or email is already registered."""
        if username in self._users_by_username:
            return True
        return any(u.email == email for u in self._users_by_id.values())

    def all(self):
        """Return all stored users."""
        return list(self._users_by_id.values())


class UserService:
    """Holds the core business logic for user registration and authentication."""

    def __init__(self, repository=None):
        self.repository = repository or UserRepository()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def _validate_registration(self, username, email, password):
        if not username or len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long.")
        if not _EMAIL_RE.match(email or ""):
            raise ValidationError("Email address is invalid.")
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")

    def register_user(self, username, email, password):
        """Validate input, ensure uniqueness, and persist a new user."""
        self._validate_registration(username, email, password)

        if self.repository.exists(username, email):
            raise UserAlreadyExistsError(
                f"A user with username '{username}' or email '{email}' already exists."
            )

        password_hash = self._hash_password(password)
        user = self.repository.add(username, email, password_hash)
        return user

    def get_user(self, user_id):
        """Retrieve a user by id, raising if not found."""
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(f"User with id {user_id} was not found.")
        return user

    def authenticate(self, username, password):
        """Verify credentials and return the matching user."""
        user = self.repository.get_by_username(username)
        if user is None:
            raise AuthenticationError("Invalid username or password.")
        if user.password_hash != self._hash_password(password):
            raise AuthenticationError("Invalid username or password.")
        return user
"""Domain/model layer: entities, repository and registration business logic."""

import re
import uuid
import hashlib


class User:
    """Represents a registered user entity."""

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


class UserValidationError(Exception):
    """Raised when submitted user registration data fails validation."""


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""


class UserRepository:
    """In-memory persistence store for User entities."""

    def __init__(self):
        self._users_by_username = {}

    def exists(self, username):
        """Return True if a user with the given username is stored."""
        return username in self._users_by_username

    def save(self, user):
        """Persist a User instance, keyed by username."""
        self._users_by_username[user.username] = user

    def find_by_username(self, username):
        """Return a User by username, or None if not found."""
        return self._users_by_username.get(username)

    def list_all(self):
        """Return all stored users as a list."""
        return list(self._users_by_username.values())


class UserRegistrationService:
    """Business logic for validating and registering new users."""

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, repository):
        self._repository = repository

    def _validate(self, username, email, password):
        """Validate raw registration input, raising UserValidationError on failure."""
        if not username or len(username) < 3:
            raise UserValidationError("Username must be at least 3 characters long.")
        if not email or not self._EMAIL_RE.match(email):
            raise UserValidationError("Email address is invalid.")
        if not password or len(password) < 6:
            raise UserValidationError("Password must be at least 6 characters long.")

    def _hash_password(self, password):
        """Produce a simple salted hash of the password (demo purposes only)."""
        salt = "static-demo-salt"
        return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

    def register_user(self, username, email, password):
        """Validate input, ensure uniqueness, create and persist a new User."""
        self._validate(username, email, password)

        if self._repository.exists(username):
            raise UserAlreadyExistsError(f"Username '{username}' is already taken.")

        user_id = str(uuid.uuid4())
        password_hash = self._hash_password(password)
        user = User(user_id, username, email, password_hash)
        self._repository.save(user)
        return user

    def get_user(self, username):
        """Retrieve a user by username, or None if not present."""
        return self._repository.find_by_username(username)

    def list_users(self):
        """Return all registered users."""
        return self._repository.list_all()
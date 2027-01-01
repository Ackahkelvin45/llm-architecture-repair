"""Domain/model layer: entities, repository, and business logic service."""

import re
import uuid


class User:
    """Represents a registered user entity."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Serialize the user entity to a plain dict (no sensitive data)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class ValidationError(Exception):
    """Raised when input data fails domain validation rules."""


class DuplicateUserError(Exception):
    """Raised when attempting to register a user that already exists."""


class UserRepository:
    """In-memory persistence store for User entities."""

    def __init__(self):
        self._users_by_email = {}
        self._users_by_id = {}

    def exists_by_email(self, email):
        """Return True if a user with the given email is already stored."""
        return email in self._users_by_email

    def save(self, user):
        """Persist a new user entity."""
        self._users_by_email[user.email] = user
        self._users_by_id[user.user_id] = user

    def find_by_id(self, user_id):
        """Retrieve a user by id, or None if not found."""
        return self._users_by_id.get(user_id)

    def find_by_email(self, email):
        """Retrieve a user by email, or None if not found."""
        return self._users_by_email.get(email)

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._users_by_id.values())


class UserService:
    """Business logic for registering and retrieving users."""

    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, repository):
        self._repository = repository

    def _hash_password(self, raw_password):
        """Produce a trivial deterministic hash for demonstration purposes."""
        return "hashed$" + "".join(reversed(raw_password))

    def _validate_registration(self, username, email, password):
        """Validate registration input, raising ValidationError on failure."""
        if not username or len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long.")
        if not self.EMAIL_PATTERN.match(email or ""):
            raise ValidationError("Email address is not valid.")
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")

    def register_user(self, username, email, password):
        """Register a new user after validating input and checking duplicates."""
        self._validate_registration(username, email, password)

        if self._repository.exists_by_email(email):
            raise DuplicateUserError(f"User with email '{email}' already exists.")

        user_id = str(uuid.uuid4())
        password_hash = self._hash_password(password)
        user = User(user_id, username, email, password_hash)
        self._repository.save(user)
        return user

    def get_user(self, user_id):
        """Retrieve a single user entity by id."""
        return self._repository.find_by_id(user_id)

    def list_users(self):
        """Retrieve all registered users."""
        return self._repository.all_users()
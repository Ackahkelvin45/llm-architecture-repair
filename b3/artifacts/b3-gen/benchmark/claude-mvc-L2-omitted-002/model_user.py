"""Model layer: domain entities, repository, and business-logic service."""

import hashlib
import itertools
import re


class User:
    """Domain entity representing a registered user."""

    def __init__(self, user_id, name, email, password_hash):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a plain dict representation (no sensitive data)."""
        return {
            "id": self.user_id,
            "name": self.name,
            "email": self.email,
        }


class DuplicateEmailError(Exception):
    """Raised when attempting to register an email that already exists."""


class InvalidRegistrationDataError(Exception):
    """Raised when registration input fails validation rules."""


class UserRepository:
    """In-memory persistence layer for User entities."""

    def __init__(self):
        self._users_by_id = {}
        self._users_by_email = {}
        self._id_counter = itertools.count(1)

    def exists_by_email(self, email):
        """Return True if a user with the given email is already stored."""
        return email.lower() in self._users_by_email

    def save(self, name, email, password_hash):
        """Persist a new user and return the created User instance."""
        user_id = next(self._id_counter)
        user = User(user_id, name, email, password_hash)
        self._users_by_id[user_id] = user
        self._users_by_email[email.lower()] = user
        return user

    def find_by_id(self, user_id):
        """Return a User by id or None if not found."""
        return self._users_by_id.get(user_id)

    def find_by_email(self, email):
        """Return a User by email or None if not found."""
        return self._users_by_email.get(email.lower())

    def list_all(self):
        """Return all stored users."""
        return list(self._users_by_id.values())


class UserRegistrationService:
    """Business logic for validating and registering new users."""

    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, repository):
        self._repository = repository

    def _validate(self, name, email, password):
        """Run validation rules, raising InvalidRegistrationDataError on failure."""
        if not name or not name.strip():
            raise InvalidRegistrationDataError("Name must not be empty.")
        if not email or not self._EMAIL_PATTERN.match(email):
            raise InvalidRegistrationDataError("Email is not a valid address.")
        if not password or len(password) < 8:
            raise InvalidRegistrationDataError(
                "Password must be at least 8 characters long."
            )

    @staticmethod
    def _hash_password(password):
        """Produce a deterministic hash of the password (demo only)."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, name, email, password):
        """Validate input, enforce uniqueness, and persist a new user.

        Returns the created User entity.
        Raises InvalidRegistrationDataError or DuplicateEmailError on failure.
        """
        self._validate(name, email, password)

        if self._repository.exists_by_email(email):
            raise DuplicateEmailError(f"Email '{email}' is already registered.")

        password_hash = self._hash_password(password)
        user = self._repository.save(name.strip(), email.strip(), password_hash)
        return user

    def get_user(self, user_id):
        """Retrieve a user by id."""
        return self._repository.find_by_id(user_id)

    def list_users(self):
        """Return all registered users."""
        return self._repository.list_all()
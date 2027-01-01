"""Model layer: domain entities, repository and business logic (Service)."""

import re


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""


class InvalidRegistrationDataError(Exception):
    """Raised when registration input data fails validation rules."""


class User:
    """Domain entity representing a registered user."""

    def __init__(self, user_id, username, password_hash, email):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.email = email

    def to_dict(self):
        """Return a safe, serializable representation of the user (no password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class UserRepository:
    """In-memory persistence layer for User entities."""

    def __init__(self):
        self._users_by_username = {}
        self._next_id = 1

    def exists(self, username):
        """Check whether a username is already taken."""
        return username in self._users_by_username

    def add(self, username, password_hash, email):
        """Persist a new user and return the created User instance."""
        if self.exists(username):
            raise UserAlreadyExistsError(f"Username '{username}' is already taken.")
        user = User(self._next_id, username, password_hash, email)
        self._users_by_username[username] = user
        self._next_id += 1
        return user

    def get_by_username(self, username):
        """Retrieve a user by username, or None if not found."""
        return self._users_by_username.get(username)


class UserRegistrationService:
    """Core business logic for registering new users (the 'Service' class)."""

    USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]{3,20}$")
    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository):
        self._repository = repository

    def register(self, username, password, email):
        """Validate input, enforce business rules, and register a new user."""
        self._validate_username(username)
        self._validate_password(password)
        self._validate_email(email)

        if self._repository.exists(username):
            raise UserAlreadyExistsError(f"Username '{username}' is already taken.")

        password_hash = self._hash_password(password)
        user = self._repository.add(username, password_hash, email)
        return user

    def _validate_username(self, username):
        if not username or not self.USERNAME_PATTERN.match(username):
            raise InvalidRegistrationDataError(
                "Username must be 3-20 characters of letters, digits, or underscores."
            )

    def _validate_password(self, password):
        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            raise InvalidRegistrationDataError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long."
            )

    def _validate_email(self, email):
        if not email or not self.EMAIL_PATTERN.match(email):
            raise InvalidRegistrationDataError("Email address is not valid.")

    def _hash_password(self, password):
        """Produce a simple deterministic hash for demonstration purposes only."""
        digest = 0
        for char in password:
            digest = (digest * 31 + ord(char)) % 1_000_000_007
        return f"hashed:{digest}"
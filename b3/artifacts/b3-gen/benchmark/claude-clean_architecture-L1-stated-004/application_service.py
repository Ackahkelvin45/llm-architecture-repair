"""Application layer: orchestrates the user registration use case.

This module contains the RegistrationService, which coordinates domain
entities and the repository abstraction to implement the registration
use case. It depends only on the domain layer, never on presentation
or infrastructure, in accordance with Clean Architecture dependency
rules.
"""

import hashlib
import os

from domain_entity import User, Email, WeakPasswordError, DomainError
from domain_repository import UserRepository


class DuplicateUserError(DomainError):
    """Raised when attempting to register a username or email that already exists."""


class PasswordHasher:
    """Encapsulates the (simplified) password hashing policy for the application.

    Uses only the standard library's hashlib with a random salt, avoiding any
    third-party dependency while keeping hashing logic out of the domain and
    infrastructure layers.
    """

    def hash(self, plain_password: str) -> str:
        """Return a salted hash string for the given plain-text password."""
        salt = os.urandom(16).hex()
        digest = hashlib.sha256((salt + plain_password).encode("utf-8")).hexdigest()
        return f"{salt}${digest}"

    def verify(self, plain_password: str, password_hash: str) -> bool:
        """Check whether plain_password matches the stored password_hash."""
        try:
            salt, digest = password_hash.split("$", 1)
        except ValueError:
            return False
        candidate = hashlib.sha256((salt + plain_password).encode("utf-8")).hexdigest()
        return candidate == digest


class RegistrationService:
    """Application service holding the business logic for registering a user.

    It validates input through domain value objects, enforces uniqueness
    constraints via the repository abstraction, hashes passwords through the
    PasswordHasher, and persists the resulting User entity.
    """

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository: UserRepository, hasher: PasswordHasher = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register_user(self, username: str, email_raw: str, password: str) -> User:
        """Register a new user and return the created domain entity.

        Raises DuplicateUserError if the username or email is already taken,
        WeakPasswordError if the password policy is violated, and
        InvalidEmailError (bubbled up from the domain) for malformed emails.
        """
        if len(password) < self.MIN_PASSWORD_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long"
            )

        email = Email(email_raw)

        if self._repository.get_by_username(username) is not None:
            raise DuplicateUserError(f"Username '{username}' is already taken")

        if self._repository.exists_with_email(email.value):
            raise DuplicateUserError(f"Email '{email.value}' is already registered")

        password_hash = self._hasher.hash(password)
        user = User.new(username=username, email=email, password_hash=password_hash)
        self._repository.add(user)
        return user
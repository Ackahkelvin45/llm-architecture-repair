"""Application layer: use-case orchestration and ports.

Defines the abstract repository port and the UserRegistrationService,
which contains the business logic for registering a new user. This
layer depends only on the domain layer, never on infrastructure or
presentation concerns.
"""

import hashlib
import uuid
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Email, Password, User, DomainError


class DuplicateUserError(DomainError):
    """Raised when attempting to register an email that already exists."""


class UserRepository(ABC):
    """Port (abstract interface) for user persistence.

    Concrete implementations live in the infrastructure layer and are
    injected into the application service, keeping this layer free of
    storage details.
    """

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return a user matching the given email, or None."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new or updated user."""


class PasswordHasher(ABC):
    """Port for hashing passwords, kept out of the domain layer."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a hashed representation of the raw password."""


class Sha256PasswordHasher(PasswordHasher):
    """Simple SHA-256 based password hasher (for demo purposes only)."""

    def hash(self, raw_password: str) -> str:
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class UserRegistrationService:
    """Application service holding the user-registration business logic.

    Coordinates domain validation, uniqueness checks, password hashing
    and persistence, without knowing how any of the ports are
    concretely implemented.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher

    def register(self, email_str: str, raw_password: str) -> User:
        """Register a new user and return the created domain entity.

        Raises DuplicateUserError if the email is already taken, or
        domain errors (InvalidEmailError / WeakPasswordError) if the
        input fails validation.
        """
        email = Email(email_str)
        Password(raw_password)  # validate strength before hashing

        if self._repository.find_by_email(str(email)) is not None:
            raise DuplicateUserError(f"Email '{email}' is already registered")

        user = User(
            user_id=str(uuid.uuid4()),
            email=email,
            password_hash=self._hasher.hash(raw_password),
        )
        self._repository.save(user)
        return user

    def deactivate_user(self, email_str: str) -> User:
        """Deactivate an existing user's account."""
        email = Email(email_str)
        user = self._repository.find_by_email(str(email))
        if user is None:
            raise DomainError(f"No user found with email '{email}'")
        user.deactivate()
        self._repository.save(user)
        return user
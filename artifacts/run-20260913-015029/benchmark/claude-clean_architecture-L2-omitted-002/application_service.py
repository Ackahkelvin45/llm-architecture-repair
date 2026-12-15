"""Application layer: use-case orchestration and business logic.

This module coordinates domain entities and abstract ports (interfaces)
to implement the "register user" use case. It knows nothing about how
data is stored or how requests arrive; it only depends on the domain
layer and on abstractions it defines itself.
"""

import hashlib
import uuid
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User, Email, Password, DomainError


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register an email that is already taken."""


class UserRepository(ABC):
    """Port (interface) describing persistence operations needed by the
    application layer. Infrastructure implementations must satisfy this
    contract without the application layer knowing the concrete details.
    """

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Return a User with the given email, or None if not found."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new or updated User."""


class PasswordHasher(ABC):
    """Port describing password hashing behaviour."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a secure hash of the raw password."""


class Sha256PasswordHasher(PasswordHasher):
    """A simple, dependency-free password hasher used as a default
    application-layer collaborator (deterministic, not for production
    use, but requires no third-party libraries).
    """

    def hash(self, raw_password: str) -> str:
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class UserRegistrationResult:
    """Simple DTO returned by the service describing the outcome."""

    def __init__(self, user_id: str, email: str):
        self.user_id = user_id
        self.email = email

    def __repr__(self) -> str:
        return f"UserRegistrationResult(user_id={self.user_id!r}, email={self.email!r})"


class UserRegistrationService:
    """Application service holding the business logic for registering
    a new user. Depends only on ports (UserRepository, PasswordHasher)
    and domain entities/value objects, never on concrete infrastructure
    or presentation details.
    """

    def __init__(self, repository: UserRepository, hasher: Optional[PasswordHasher] = None):
        self._repository = repository
        self._hasher = hasher or Sha256PasswordHasher()

    def register(self, raw_email: str, raw_password: str) -> UserRegistrationResult:
        """Execute the "register user" use case.

        Validates input via domain value objects, enforces uniqueness,
        hashes the password, creates the User entity, and persists it
        through the repository port.
        """
        try:
            email = Email(raw_email)
            password = Password(raw_password)
        except DomainError as exc:
            # Re-raise as-is; presentation layer decides how to render it.
            raise

        existing = self._repository.get_by_email(str(email))
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User(
            user_id=str(uuid.uuid4()),
            email=email,
            password_hash=self._hasher.hash(password.value),
        )
        self._repository.save(user)

        return UserRegistrationResult(user_id=user.user_id, email=str(user.email))
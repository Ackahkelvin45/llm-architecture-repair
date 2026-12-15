"""Application layer: use cases orchestrating domain objects.

This layer depends only on the domain layer (entities + repository
interfaces), never on infrastructure or presentation details.
"""

import hashlib
from dataclasses import dataclass

from domain_entity import Email, User, WeakPasswordError, DuplicateUserError
from domain_repository import UserRepository


@dataclass
class RegistrationResult:
    """DTO returned by the application layer after a registration attempt."""

    user_id: str
    email: str


class PasswordHasher:
    """Simple helper class encapsulating password hashing logic."""

    @staticmethod
    def hash(password: str) -> str:
        """Return a deterministic hash of the given password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()


class UserRegistrationService:
    """Application service implementing the user registration use case.

    This class contains the core orchestration/business logic for
    registering a new user, coordinating domain entities and the
    repository port without knowing about any concrete infrastructure.
    """

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def register(self, raw_email: str, raw_password: str) -> RegistrationResult:
        """Register a new user, enforcing business rules.

        Raises:
            InvalidEmailError: if the email is malformed.
            WeakPasswordError: if the password does not meet requirements.
            DuplicateUserError: if a user with the same email already exists.
        """
        email = Email(raw_email)

        if len(raw_password) < self.MIN_PASSWORD_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long"
            )

        existing = self._user_repository.find_by_email(str(email))
        if existing is not None:
            raise DuplicateUserError(f"User with email '{email}' already exists")

        password_hash = PasswordHasher.hash(raw_password)
        user = User.create(email=email, password_hash=password_hash)
        self._user_repository.save(user)

        return RegistrationResult(user_id=user.user_id, email=str(user.email))

    def deactivate_user(self, user_id: str) -> None:
        """Use case: deactivate an existing user account."""
        user = self._user_repository.find_by_id(user_id)
        if user is None:
            raise DomainLookupError(f"No user found with id '{user_id}'")
        user.deactivate()
        self._user_repository.save(user)


class DomainLookupError(Exception):
    """Raised when an entity cannot be located by the application layer."""
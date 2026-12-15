"""Application layer: orchestrates use cases using domain objects.

This module contains the business logic for the "register user"
use case. It depends only on domain abstractions (entities and the
repository interface), never on infrastructure or presentation code.
"""
import hashlib
from dataclasses import dataclass

from domain_entity import Email, User, WeakPasswordError, DomainError
from domain_repository import UserRepository


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register an email that is already taken."""


@dataclass
class RegistrationResult:
    """Data returned to callers after a successful registration."""
    user_id: int
    email: str


class PasswordHasher:
    """Utility class responsible for hashing passwords.

    Kept simple (SHA-256) since only plain-Python stdlib is allowed;
    a real system would use a dedicated password hashing algorithm.
    """

    @staticmethod
    def hash(raw_password: str) -> str:
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    @staticmethod
    def is_strong_enough(raw_password: str) -> bool:
        return len(raw_password) >= 8 and any(c.isdigit() for c in raw_password)


class UserRegistrationService:
    """Application service implementing the user registration use case.

    This class contains the business logic that coordinates domain
    entities and the repository abstraction to fulfill the use case,
    while staying independent of any specific storage or delivery
    mechanism.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, raw_email: str, raw_password: str) -> RegistrationResult:
        """Register a new user, returning a RegistrationResult.

        Raises:
            InvalidEmailError: if the email is malformed.
            WeakPasswordError: if the password fails the strength policy.
            UserAlreadyExistsError: if the email is already registered.
        """
        email = Email(raw_email)  # may raise InvalidEmailError

        if not PasswordHasher.is_strong_enough(raw_password):
            raise WeakPasswordError(
                "Password must be at least 8 characters and contain a digit."
            )

        if self._repository.get_by_email(str(email)) is not None:
            raise UserAlreadyExistsError(f"Email already registered: {email}")

        password_hash = PasswordHasher.hash(raw_password)
        user_id = self._repository.next_id()
        user = User(user_id=user_id, email=email, password_hash=password_hash)

        saved_user = self._repository.save(user)
        return RegistrationResult(user_id=saved_user.user_id, email=str(saved_user.email))
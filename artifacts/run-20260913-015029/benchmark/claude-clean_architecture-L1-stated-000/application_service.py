"""Application layer: use-case orchestration for user registration.

This module depends only inward on the domain layer (entities and the
repository abstraction). It does not import anything from the
presentation layer, satisfying the constraint that application must
not import presentation.

It may depend on infrastructure only to provide a convenient default
factory for wiring a concrete repository implementation; the core
service class itself depends solely on the abstract UserRepository.
"""

import hashlib

from domain_entity import User, Email, InvalidPasswordError
from domain_repository import UserRepository, DuplicateUserError


class RegistrationRequest:
    """Application-layer DTO carrying raw registration input."""

    def __init__(self, email: str, plain_password: str):
        self.email = email
        self.plain_password = plain_password


class RegistrationResult:
    """Application-layer DTO describing the outcome of a registration."""

    def __init__(self, user_id: int, email: str):
        self.user_id = user_id
        self.email = email


class UserRegistrationService:
    """Business logic for registering new users.

    Coordinates domain validation with persistence through the
    UserRepository abstraction, without knowledge of any concrete
    storage or delivery mechanism.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Register a new user.

        Raises:
            InvalidEmailError, InvalidPasswordError: on invalid input.
            DuplicateUserError: if the email is already registered.
        """
        email = Email(request.email)

        if len(request.plain_password) < 8:
            raise InvalidPasswordError("Password must be at least 8 characters")

        if self._repository.find_by_email(email) is not None:
            raise DuplicateUserError(f"Email '{email}' is already registered")

        password_hash = self._hash_password(request.plain_password)
        user_id = self._repository.next_id()
        user = User(user_id=user_id, email=email, password_hash=password_hash)
        stored = self._repository.save(user)

        return RegistrationResult(user_id=stored.user_id, email=str(stored.email))

    @staticmethod
    def _hash_password(plain_password: str) -> str:
        return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()


def create_default_registration_service() -> UserRegistrationService:
    """Composition helper wiring the default in-memory infrastructure.

    Kept in the application layer so that the presentation layer never
    needs to import infrastructure directly, per the architectural
    constraints of this exercise.
    """
    from infrastructure_repository import InMemoryUserRepository

    repository = InMemoryUserRepository()
    return UserRegistrationService(repository)
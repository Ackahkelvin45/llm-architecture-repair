"""Application layer: use cases orchestrating domain objects via ports.

Depends only on the domain layer, never on infrastructure or presentation.
"""

import hashlib
from dataclasses import dataclass

from domain_entity import (
    User,
    Email,
    Username,
    DuplicateUserError,
    DomainError,
)
from domain_repository import UserRepositoryPort


@dataclass
class RegistrationRequest:
    """Input DTO carrying raw registration data from the outside world."""
    username: str
    email: str
    password: str


@dataclass
class RegistrationResult:
    """Output DTO describing the outcome of a successful registration."""
    user_id: str
    username: str
    email: str


class PasswordHasher:
    """Small helper class responsible for one-way password hashing."""

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Return a deterministic SHA-256 hash of the given password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class UserRegistrationService:
    """Application service (use case) implementing user registration logic.

    This is the orchestration point: it validates input via domain value
    objects, checks business rules through the repository port, and
    persists the resulting entity.
    """

    def __init__(self, repository: UserRepositoryPort, hasher: PasswordHasher = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Execute the user-registration use case.

        Raises DomainError subclasses on validation or business rule
        violations. Returns a RegistrationResult DTO on success.
        """
        if len(request.password) < 6:
            raise DomainError("password must be at least 6 characters long")

        username = Username(request.username)
        email = Email(request.email)

        if self._repository.find_by_email(email.value) is not None:
            raise DuplicateUserError(f"email '{email.value}' is already registered")
        if self._repository.find_by_username(username.value) is not None:
            raise DuplicateUserError(f"username '{username.value}' is already taken")

        password_hash = self._hasher.hash_password(request.password)
        user = User.create_new(username=username, email=email, password_hash=password_hash)
        self._repository.save(user)

        return RegistrationResult(
            user_id=user.user_id,
            username=user.username.value,
            email=user.email.value,
        )
"""Application layer: use-case orchestration for user registration.

Depends only on domain abstractions (entities, value objects, repository
interface). Must never import presentation or infrastructure modules.
"""

import hashlib
import uuid
from dataclasses import dataclass

from domain_entity import User, Email, DomainError
from domain_repository import UserRepository


class ApplicationError(Exception):
    """Raised when a use case cannot be completed for business reasons."""


@dataclass
class RegisterUserRequest:
    """Input data required to register a new user."""
    username: str
    email: str
    password: str


@dataclass
class RegisterUserResult:
    """Output data returned after a successful registration."""
    user_id: str
    username: str
    email: str


class PasswordHasher:
    """Small helper class responsible for deriving password hashes."""

    def hash(self, raw_password: str) -> str:
        """Return a deterministic hash of the supplied raw password."""
        if not raw_password or len(raw_password) < 6:
            raise ApplicationError("Password must be at least 6 characters long")
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class UserRegistrationService:
    """Business logic for registering new users.

    Coordinates validation, uniqueness checks, password hashing and
    persistence through the repository abstraction.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register(self, request: RegisterUserRequest) -> RegisterUserResult:
        """Execute the user registration use case.

        Raises ApplicationError for business rule violations such as
        duplicate usernames or invalid input data.
        """
        if self._repository.exists(request.username):
            raise ApplicationError(f"Username already taken: {request.username}")

        try:
            email = Email(request.email)
        except DomainError as exc:
            raise ApplicationError(str(exc)) from exc

        password_hash = self._hasher.hash(request.password)

        try:
            user = User(
                user_id=str(uuid.uuid4()),
                username=request.username,
                email=email,
                password_hash=password_hash,
            )
        except DomainError as exc:
            raise ApplicationError(str(exc)) from exc

        self._repository.add(user)

        return RegisterUserResult(
            user_id=user.user_id,
            username=user.username,
            email=user.email.value,
        )
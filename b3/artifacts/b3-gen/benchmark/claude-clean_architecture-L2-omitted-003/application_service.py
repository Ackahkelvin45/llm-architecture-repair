"""Application layer: use-case orchestration for user registration."""

from dataclasses import dataclass

from domain_entity import User, Email, DomainError
from domain_repository import UserRepository


class ApplicationError(Exception):
    """Raised when a use case cannot be completed due to application rules."""


@dataclass
class RegisterUserRequest:
    """Input data transfer object for the registration use case."""
    username: str
    email: str
    password: str


@dataclass
class RegisterUserResult:
    """Output data transfer object describing the outcome of registration."""
    user_id: str
    username: str
    email: str


class PasswordHasher:
    """Port describing how passwords are hashed.

    The application layer depends only on this abstraction; the actual
    hashing algorithm is supplied by the infrastructure layer.
    """

    def hash(self, raw_password: str) -> str:
        """Hash a raw password. Must be implemented by infrastructure."""
        raise NotImplementedError


class UserRegistrationService:
    """Business logic that coordinates user registration.

    This is the central use-case class: it validates input, enforces
    uniqueness rules, and persists new users through the repository port.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher

    def register(self, request: RegisterUserRequest) -> RegisterUserResult:
        """Execute the user registration use case and return the result."""
        if not request.password or len(request.password) < 6:
            raise ApplicationError("Password must be at least 6 characters long")

        try:
            email = Email(request.email)
        except DomainError as exc:
            raise ApplicationError(str(exc)) from exc

        if self._repository.exists_by_username(request.username):
            raise ApplicationError(f"Username '{request.username}' is already taken")

        if self._repository.exists_by_email(email.value):
            raise ApplicationError(f"Email '{email.value}' is already registered")

        password_hash = self._hasher.hash(request.password)

        try:
            user = User(username=request.username, email=email, password_hash=password_hash)
        except DomainError as exc:
            raise ApplicationError(str(exc)) from exc

        self._repository.add(user)

        return RegisterUserResult(user_id=user.id, username=user.username, email=user.email.value)
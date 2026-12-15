"""Application layer: use case orchestration and business logic.

The UserRegistrationService coordinates domain entities and ports to
fulfill the "register a new user" use case. It contains business logic
but delegates persistence and cross-cutting concerns to injected ports.
"""

from dataclasses import dataclass

from domain_entity import User, DomainError
from application_ports import UserRepositoryPort, PasswordHasherPort, IdGeneratorPort


class ApplicationError(Exception):
    """Raised when a use case cannot be completed due to business rules."""


@dataclass
class RegistrationRequest:
    """Data Transfer Object carrying raw registration input."""

    username: str
    email: str
    password: str


@dataclass
class RegistrationResult:
    """Data Transfer Object carrying the outcome of a registration."""

    user_id: str
    username: str
    email: str


class UserRegistrationService:
    """Holds the business logic for registering new users.

    This service depends only on abstract ports, allowing infrastructure
    details (storage, hashing algorithm, id generation) to be swapped
    without touching the use case logic.
    """

    def __init__(
        self,
        repository: UserRepositoryPort,
        hasher: PasswordHasherPort,
        id_generator: IdGeneratorPort,
    ):
        self._repository = repository
        self._hasher = hasher
        self._id_generator = id_generator

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Register a new user, enforcing uniqueness and password rules."""
        if len(request.password) < 6:
            raise ApplicationError("Password must be at least 6 characters long.")

        existing = self._repository.find_by_email(request.email)
        if existing is not None:
            raise ApplicationError(f"Email already registered: {request.email}")

        password_hash = self._hasher.hash(request.password)
        new_id = self._id_generator.new_id()

        try:
            user = User(
                user_id=new_id,
                username=request.username,
                email=request.email,
                password_hash=password_hash,
            )
        except DomainError as exc:
            raise ApplicationError(str(exc)) from exc

        self._repository.save(user)

        return RegistrationResult(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
        )

    def authenticate(self, email: str, password: str) -> RegistrationResult:
        """Verify credentials and return the matching user's public data."""
        user = self._repository.find_by_email(email)
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise ApplicationError("Invalid email or password.")

        return RegistrationResult(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
        )
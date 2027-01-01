"""Application layer: use cases orchestrating domain objects via ports.

The RegistrationService contains the business logic for registering a
new user: validating input through domain value objects, checking
uniqueness, hashing the password and persisting the resulting entity.
It depends only on abstractions defined in application_interfaces.
"""

from dataclasses import dataclass

from domain_entities import User, Email, Password, DomainError
from application_interfaces import UserRepository, PasswordHasher, IdGenerator


class RegistrationError(Exception):
    """Raised when a registration request cannot be fulfilled."""


class EmailAlreadyTakenError(RegistrationError):
    """Raised when attempting to register with an email already in use."""


@dataclass
class RegistrationRequest:
    """Input data transfer object for a registration attempt."""
    username: str
    email: str
    password: str


@dataclass
class RegistrationResult:
    """Output data transfer object describing a successful registration."""
    user_id: str
    username: str
    email: str


class RegistrationService:
    """Business logic for registering new users (the core use case)."""

    def __init__(
        self,
        repository: UserRepository,
        hasher: PasswordHasher,
        id_generator: IdGenerator,
    ):
        self._repository = repository
        self._hasher = hasher
        self._id_generator = id_generator

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Validate, persist and return the newly created user."""
        try:
            email = Email(request.email)
            password = Password(request.password)
        except DomainError as exc:
            raise RegistrationError(str(exc)) from exc

        if self._repository.exists_by_email(email):
            raise EmailAlreadyTakenError(
                f"Email '{email.address}' is already registered"
            )

        password_hash = self._hasher.hash(password.plain_text)
        user_id = self._id_generator.new_id()
        user = User(
            user_id=user_id,
            username=request.username,
            email=email,
            password_hash=password_hash,
        )

        self._repository.save(user)

        return RegistrationResult(
            user_id=user.user_id,
            username=user.username,
            email=user.email.address,
        )
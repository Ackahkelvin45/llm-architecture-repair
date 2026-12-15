"""Application layer: use case orchestration and business logic.

The UserRegistrationService coordinates domain entities and repository
ports to fulfill the 'register a new user' use case. It contains business
logic but delegates persistence and hashing details to injected ports.
"""

from dataclasses import dataclass

from application_interfaces import PasswordHasher, UserRepository
from domain_entity import DomainError, User


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register an email that is already taken."""


@dataclass
class RegistrationResult:
    """Data returned to callers after a successful registration."""

    user_id: str
    email: str


class UserRegistrationService:
    """Application service implementing the user registration use case.

    This class embodies the core business logic of the feature: validating
    input, enforcing uniqueness, hashing passwords, and persisting the new
    user, all through abstract ports rather than concrete implementations.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher) -> None:
        self._repository = repository
        self._hasher = hasher

    def register(self, email: str, raw_password: str) -> RegistrationResult:
        """Register a new user.

        Args:
            email: candidate email address.
            raw_password: candidate plaintext password.

        Returns:
            RegistrationResult with the newly created user's id and email.

        Raises:
            UserAlreadyExistsError: if the email is already registered.
            InvalidEmailError: if the email fails domain validation.
            WeakPasswordError: if the password fails domain validation.
        """
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"Email '{email}' is already registered")

        User.validate_password_strength(raw_password)

        password_hash = self._hasher.hash(raw_password)
        user_id = self._repository.next_id()

        user = User(user_id=user_id, email=email, password_hash=password_hash)
        self._repository.save(user)

        return RegistrationResult(user_id=user.user_id, email=user.email)
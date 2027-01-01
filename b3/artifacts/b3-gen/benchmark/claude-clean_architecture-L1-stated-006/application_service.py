"""Application layer: use-case orchestration for user registration.

Depends only on the domain layer (entities and repository interface),
never on presentation or infrastructure.
"""

from domain_entity import (
    User,
    Username,
    Email,
    DuplicateUserError,
    InvalidEmailError,
    InvalidUsernameError,
)
from domain_repository import UserRepository


class RegisterUserRequest:
    """Input DTO carrying raw data for a registration use case."""

    def __init__(self, username: str, email: str, password: str):
        self.username = username
        self.email = email
        self.password = password


class RegisterUserResponse:
    """Output DTO carrying the result of a successful registration."""

    def __init__(self, user_id: int, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email


class PasswordHasher:
    """Simple application-level helper to hash passwords.

    Kept deliberately naive (no external crypto libraries) to satisfy the
    'plain Python only' constraint while still separating the concern.
    """

    def hash(self, raw_password: str) -> str:
        """Return a deterministic pseudo-hash of the given password."""
        if not raw_password or len(raw_password) < 6:
            raise ValueError("Password must be at least 6 characters long")
        salted = "salt::" + raw_password
        return str(abs(hash(salted)))


class RegistrationService:
    """Application service implementing the 'register a new user' use case.

    Holds the core business logic coordinating domain validation and
    repository persistence, independent of any delivery mechanism.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register_user(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Validate, check uniqueness, and persist a new user.

        Raises domain exceptions on validation or duplication failures.
        """
        username = Username(request.username)
        email = Email(request.email)

        if self._repository.exists_with_username(username.value):
            raise DuplicateUserError(f"Username '{username.value}' is already taken")
        if self._repository.exists_with_email(email.value):
            raise DuplicateUserError(f"Email '{email.value}' is already registered")

        password_hash = self._hasher.hash(request.password)
        user_id = self._repository.next_id()
        user = User(user_id, username, email, password_hash)
        self._repository.add(user)

        return RegisterUserResponse(user.user_id, user.username.value, user.email.value)
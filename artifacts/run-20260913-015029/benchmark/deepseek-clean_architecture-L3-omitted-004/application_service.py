"""Application layer: orchestrates the registration use case."""

from dataclasses import dataclass

from domain_entity import (
    PasswordHasher,
    RegistrationError,
    User,
    UserRepository,
    validate_email,
    validate_password,
)


@dataclass(frozen=True)
class RegistrationResult:
    """Value object returned to callers describing a created account."""

    user_id: str
    email: str
    display_name: str


class RegistrationService:
    """Business logic for registering a new user account."""

    def __init__(
        self,
        repository: UserRepository,
        hasher: PasswordHasher,
    ) -> None:
        self._repository = repository
        self._hasher = hasher

    def register(self, email: str, password: str, display_name: str) -> User:
        """Validate input, ensure uniqueness, and persist the new user."""
        email = email.strip().lower()
        display_name = display_name.strip()

        if not validate_email(email):
            raise RegistrationError("invalid email address")
        if not validate_password(password):
            raise RegistrationError(
                "password must be at least 8 characters long"
            )
        if not display_name:
            raise RegistrationError("display name is required")
        if self._repository.find_by_email(email) is not None:
            raise RegistrationError("email already registered")

        password_hash = self._hasher.hash(password)
        user = User.create(
            email=email,
            display_name=display_name,
            password_hash=password_hash,
        )
        self._repository.add(user)
        return user
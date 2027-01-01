from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User, Email, DomainError


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user with an email already in use."""


class UserRepository(ABC):
    """Port describing persistence operations required by the application layer."""

    @abstractmethod
    def find_by_email(self, email: Email) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> User:
        raise NotImplementedError

    @abstractmethod
    def next_identity(self) -> int:
        raise NotImplementedError


class PasswordHasher(ABC):
    """Port describing password hashing behaviour required by the application layer."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        raise NotImplementedError


class RegistrationService:
    """Application service orchestrating the user-registration use case."""

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher

    def register_user(self, username: str, email_address: str, password: str) -> User:
        """Register a new user, enforcing uniqueness and domain validation rules."""
        if not password or len(password) < 6:
            raise DomainError("Password must be at least 6 characters long")

        email = Email(email_address)

        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"Email '{email}' is already registered")

        hashed = self._hasher.hash(password)
        user = User(
            user_id=self._repository.next_identity(),
            username=username,
            email=email,
            hashed_password=hashed,
        )
        return self._repository.save(user)
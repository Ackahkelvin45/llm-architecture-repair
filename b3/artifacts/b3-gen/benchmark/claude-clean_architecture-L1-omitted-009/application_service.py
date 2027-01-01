"""Application layer: use cases, ports (interfaces) and DTOs.

Depends only on the domain layer. Defines abstract ports that outer layers
(infrastructure) must implement, following the Dependency Inversion
Principle required by Clean Architecture.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User, EmailAddress, UserAlreadyExistsError


class UserRepository(ABC):
    """Port describing persistence operations needed for user registration."""

    @abstractmethod
    def exists_by_username(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: EmailAddress) -> Optional[User]:
        """Return the User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def next_identity(self) -> int:
        """Produce a new unique identifier for a user."""
        raise NotImplementedError


class PasswordHasher(ABC):
    """Port describing how plaintext passwords are converted to hashes."""

    @abstractmethod
    def hash(self, plain_password: str) -> str:
        """Return a hashed representation of the given plaintext password."""
        raise NotImplementedError


class RegisterUserResult:
    """DTO returned by the registration use case on success."""

    def __init__(self, user_id: int, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email

    def to_dict(self) -> dict:
        """Serialize this result into a plain dictionary."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class RegistrationService:
    """Business logic for registering a new user.

    This is the central use-case class of the application layer. It
    orchestrates domain objects and ports, but contains no knowledge of
    HTTP, storage technology, or any other infrastructural detail.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher

    def register_user(self, username: str, raw_email: str,
                       plain_password: str) -> RegisterUserResult:
        """Register a new user and return a DTO describing the result.

        Raises domain errors (InvalidEmailError, UserAlreadyExistsError)
        when business rules are violated.
        """
        if not username or not username.strip():
            raise ValueError("username must not be empty")
        if not plain_password or len(plain_password) < 4:
            raise ValueError("password must be at least 4 characters long")

        email = EmailAddress(raw_email)

        if self._repository.exists_by_username(username):
            raise UserAlreadyExistsError(
                f"username '{username}' is already taken")
        if self._repository.get_by_email(email) is not None:
            raise UserAlreadyExistsError(
                f"email '{email.value}' is already registered")

        password_hash = self._hasher.hash(plain_password)
        user_id = self._repository.next_identity()
        user = User(user_id=user_id, username=username, email=email,
                    password_hash=password_hash)
        self._repository.add(user)

        return RegisterUserResult(user_id=user.user_id,
                                   username=user.username,
                                   email=user.email.value)
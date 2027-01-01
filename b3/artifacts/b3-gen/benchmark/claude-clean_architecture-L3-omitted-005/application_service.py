"""Application layer: use cases (business logic) and ports.

This module orchestrates domain entities to fulfill application-specific
use cases. It depends only on the domain layer, never on infrastructure
or presentation concerns. Infrastructure adapters implement the ports
(abstract classes) declared here.
"""

from abc import ABC, abstractmethod
from domain_entities import User, Email, DuplicateUserError


class UserRepository(ABC):
    """Port describing persistence operations needed by use cases."""

    @abstractmethod
    def find_by_email(self, email: Email):
        """Return a User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist a new user and return the stored entity (with id)."""
        raise NotImplementedError


class PasswordHasher(ABC):
    """Port describing the password hashing strategy."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a hashed representation of the raw password."""
        raise NotImplementedError


class RegistrationRequest:
    """Input DTO carrying raw registration data from the outside world."""

    def __init__(self, username: str, email: str, password: str):
        self.username = username
        self.email = email
        self.password = password


class RegistrationResult:
    """Output DTO describing the outcome of a registration attempt."""

    def __init__(self, user_id: int, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"RegistrationResult(user_id={self.user_id}, username={self.username!r}, email={self.email!r})"


class RegistrationService:
    """Application service implementing the 'register a new user' use case.

    Holds the business workflow: validate uniqueness, hash the password,
    build the domain entity and persist it through the repository port.
    This is the class that contains the core business logic coordination.
    """

    def __init__(self, user_repository: UserRepository, password_hasher: PasswordHasher):
        self._repository = user_repository
        self._hasher = password_hasher
        self._next_id_counter = 0

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Execute the registration use case and return a result DTO."""
        email = Email(request.email)

        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise DuplicateUserError(f"user with email {email.address} already exists")

        password_hash = self._hasher.hash(request.password)
        self._next_id_counter += 1
        user = User(
            user_id=self._next_id_counter,
            username=request.username,
            email=email,
            password_hash=password_hash,
        )
        stored_user = self._repository.save(user)

        return RegistrationResult(
            user_id=stored_user.user_id,
            username=stored_user.username,
            email=stored_user.email.address,
        )
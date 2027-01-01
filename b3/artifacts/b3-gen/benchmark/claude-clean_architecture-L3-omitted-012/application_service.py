"""Application layer: use cases orchestrating the domain.

Contains the RegistrationService, the central business-logic use case
for registering a new user, plus DTOs and an abstract hashing port.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from domain_entity import (
    User,
    Email,
    DomainError,
    DuplicateEmailError,
)
from domain_repository import UserRepository


class PasswordHasher(ABC):
    """Application-level port for hashing passwords.

    Implemented by the infrastructure layer; the application layer
    only knows this abstract contract.
    """

    @abstractmethod
    def hash(self, plaintext_password: str) -> str:
        """Return a secure hash for the given plaintext password."""
        raise NotImplementedError


@dataclass(frozen=True)
class RegisterUserRequest:
    """Input DTO carrying raw registration data from the outside world."""

    email: str
    password: str


@dataclass(frozen=True)
class RegisterUserResponse:
    """Output DTO describing the result of a successful registration."""

    user_id: int
    email: str


class RegistrationService:
    """Application service implementing the 'register user' use case.

    Coordinates domain objects and repository/hasher ports to fulfill
    the business rule: "each email may be registered only once".
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher

    def register(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Register a new user, enforcing domain invariants.

        Raises DomainError subclasses on invalid input or duplicates.
        """
        if not request.password or len(request.password) < 6:
            raise DomainError("Password must be at least 6 characters long")

        email = Email(request.email)

        if self._repository.get_by_email(email) is not None:
            raise DuplicateEmailError(f"Email '{email.value}' already registered")

        password_hash = self._hasher.hash(request.password)
        user_id = self._repository.next_id()
        user = User(user_id=user_id, email=email, password_hash=password_hash)

        self._repository.add(user)

        return RegisterUserResponse(user_id=user_id.value, email=email.value)
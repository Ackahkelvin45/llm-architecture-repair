"""Application layer: use cases orchestrating domain objects via ports.

Defines the abstract ports (interfaces) required by the use case as well
as the concrete UserRegistrationService implementing the business
workflow for registering a new user. This module depends only on the
domain layer, never on infrastructure or presentation.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from domain_entity import User, Email, DomainError


class UserRepositoryInterface(ABC):
    """Port describing persistence operations needed by the use case."""

    @abstractmethod
    def find_by_email(self, email: Email):
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str):
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError


class PasswordHasherInterface(ABC):
    """Port describing password hashing behaviour."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        raise NotImplementedError


class UserAlreadyExistsError(DomainError):
    """Raised when a registration attempt conflicts with an existing user."""


@dataclass
class RegistrationRequest:
    """Data transfer object carrying raw registration input."""
    username: str
    email: str
    password: str


@dataclass
class RegistrationResponse:
    """Data transfer object carrying the result of a registration attempt."""
    user_id: str
    username: str
    email: str


class UserRegistrationService:
    """Application service holding the business logic for user registration.

    Coordinates domain validation with repository and hashing ports to
    fulfil the "register a new user" use case.
    """

    def __init__(self, repository: UserRepositoryInterface, hasher: PasswordHasherInterface):
        self._repository = repository
        self._hasher = hasher

    def register_user(self, request: RegistrationRequest) -> RegistrationResponse:
        email = Email(request.email)

        if self._repository.find_by_email(email) is not None:
            raise UserAlreadyExistsError(f"Email '{email.address}' is already registered")

        if self._repository.find_by_username(request.username) is not None:
            raise UserAlreadyExistsError(f"Username '{request.username}' is already taken")

        User.validate_password_strength(request.password)
        password_hash = self._hasher.hash(request.password)

        user = User(username=request.username, email=email, password_hash=password_hash)
        self._repository.save(user)

        return RegistrationResponse(user_id=user.id, username=user.username, email=user.email.address)
"""Application layer: use-case orchestration.

Defines the ports (abstract interfaces) that the outside world must
implement, plus the UserRegistrationService which contains the business
workflow for registering a new user. This module depends only on the
domain layer, never on infrastructure or presentation details.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from domain_entity import User, Email, Password, DuplicateUserError


class UserRepository(ABC):
    """Port: persistence contract that infrastructure adapters must fulfil."""

    @abstractmethod
    def find_by_email(self, email: Email) -> Optional[User]:
        """Return a User matching the given email, or None if absent."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""


class PasswordHasher(ABC):
    """Port: password hashing contract implemented by infrastructure."""

    @abstractmethod
    def hash(self, password: Password) -> str:
        """Return a secure hash for the given password value object."""


@dataclass
class RegistrationRequest:
    """DTO carrying raw registration input from the presentation layer."""
    username: str
    email: str
    password: str


@dataclass
class RegistrationResult:
    """DTO carrying the outcome of a successful registration."""
    user_id: str
    username: str
    email: str


class UserRegistrationService:
    """Business-logic service implementing the 'register new user' use case."""

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Validate, enforce uniqueness, hash the password, and persist a new user."""
        email = Email(request.email)
        password = Password(request.password)

        if self._repository.find_by_email(email) is not None:
            raise DuplicateUserError(f"A user with email '{email}' already exists")

        password_hash = self._hasher.hash(password)
        user = User.new(username=request.username, email=email, password_hash=password_hash)
        self._repository.save(user)

        return RegistrationResult(
            user_id=user.user_id,
            username=user.username,
            email=str(user.email),
        )
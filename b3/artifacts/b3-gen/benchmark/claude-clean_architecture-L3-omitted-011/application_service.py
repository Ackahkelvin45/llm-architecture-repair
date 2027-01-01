"""Application layer: use cases orchestrating domain objects.

Defines the UserRepository port (an abstract interface) and the
UserRegistrationService, which contains the business logic for
registering a new user. This module depends only on the domain layer.
"""

import hashlib
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import (
    DuplicateUserError,
    Email,
    Password,
    User,
)


class UserRepository(ABC):
    """Port (interface) describing persistence operations for users.

    Infrastructure implementations must fulfil this contract so that the
    application layer stays independent of storage technology.
    """

    @abstractmethod
    def get_by_email(self, email: Email) -> Optional[User]:
        """Return the user with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError


class PasswordHasher:
    """Small helper class responsible for hashing raw passwords."""

    @staticmethod
    def hash(password: Password) -> str:
        """Return a deterministic hash of the given password value."""
        return hashlib.sha256(password.value.encode("utf-8")).hexdigest()


class RegistrationRequest:
    """Data Transfer Object carrying raw input for a registration attempt."""

    def __init__(self, username: str, email: str, password: str):
        self.username = username
        self.email = email
        self.password = password


class RegistrationResult:
    """Data Transfer Object carrying the outcome of a registration attempt."""

    def __init__(self, user_id: str, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email


class UserRegistrationService:
    """Application service implementing the 'register a new user' use case.

    This is where business rules around registration are coordinated:
    validating input via domain value objects, checking uniqueness,
    hashing the password and persisting the resulting entity.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher = None):
        self._repository = repository
        self._hasher = hasher or PasswordHasher()

    def register_user(self, request: RegistrationRequest) -> RegistrationResult:
        """Register a new user, returning a RegistrationResult on success.

        Raises domain exceptions (InvalidEmailError, WeakPasswordError,
        DuplicateUserError) when business rules are violated.
        """
        email = Email(request.email)
        password = Password(request.password)

        existing = self._repository.get_by_email(email)
        if existing is not None:
            raise DuplicateUserError(f"A user with email '{email.value}' already exists")

        password_hash = self._hasher.hash(password)
        user = User.create_new(
            username=request.username,
            email=email,
            password_hash=password_hash,
        )
        self._repository.add(user)

        return RegistrationResult(
            user_id=user.user_id,
            username=user.username,
            email=user.email.value,
        )
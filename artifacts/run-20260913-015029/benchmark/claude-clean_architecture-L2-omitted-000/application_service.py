"""Application layer: use cases orchestrating domain entities via ports."""

import hashlib
from abc import ABC, abstractmethod

from domain_entity import User, DomainError, InvalidEmailError


class RegistrationError(DomainError):
    """Raised when user registration cannot be completed."""
    pass


class UserRepository(ABC):
    """Port (interface) that infrastructure adapters must implement
    to provide persistence for User entities."""

    @abstractmethod
    def find_by_email(self, email: str):
        """Return a User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given User entity."""
        raise NotImplementedError


class RegistrationResult:
    """Simple data holder describing the outcome of a registration attempt."""

    def __init__(self, user_id: str, email: str):
        self.user_id = user_id
        self.email = email


class UserRegistrationService:
    """Application service containing the business logic for registering
    new users. Depends only on the UserRepository abstraction, not on
    any concrete infrastructure implementation.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, email: str, password: str) -> RegistrationResult:
        """Register a new user.

        Validates uniqueness of email, hashes the password, creates the
        domain entity, and persists it through the repository port.
        """
        if not password or len(password) < 6:
            raise RegistrationError("Password must be at least 6 characters long")

        normalized_email = email.lower().strip()
        existing = self._repository.find_by_email(normalized_email)
        if existing is not None:
            raise RegistrationError(f"Email '{normalized_email}' is already registered")

        password_hash = self._hash_password(password)

        try:
            user = User.new(email=normalized_email, password_hash=password_hash)
        except InvalidEmailError as exc:
            raise RegistrationError(str(exc)) from exc

        self._repository.save(user)
        return RegistrationResult(user_id=user.user_id, email=user.email)

    @staticmethod
    def _hash_password(password: str) -> str:
        """Deterministically hash a password using a standard library
        algorithm (no third-party dependencies)."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
"""Ports (interfaces) required and provided by the core domain.

This module belongs to the *ports* layer. It must not import the core
entities nor any adapter implementation.
"""

from abc import ABC, abstractmethod
import adapters_api
import core_entity


class UserRepositoryPort(ABC):
    """Driven port describing how users are persisted."""

    @abstractmethod
    def find_by_email(self, email: str) -> dict:
        """Return a stored user record or None if not present."""
        raise NotImplementedError

    @abstractmethod
    def save(self, record: dict) -> None:
        """Persist a user record."""
        raise NotImplementedError


class PasswordHasherPort(ABC):
    """Driven port describing password hashing behaviour."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a deterministic hash for the given password."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Driven port for notifying a user of successful registration."""

    @abstractmethod
    def send_welcome(self, email: str) -> None:
        """Send a welcome message to the given email address."""
        raise NotImplementedError

    def _seed_use_registrationapiadapter(self, dep: adapters_api.RegistrationApiAdapter):
        return dep

    def _seed_use_user(self, dep: core_entity.User):
        return dep


class RegistrationPresenterPort(ABC):
    """Driving port consumed by the outside world to register users."""

    @abstractmethod
    def register(self, email: str, password: str) -> dict:
        """Register a new user and return a result payload."""
        raise NotImplementedError


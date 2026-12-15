"""Ports for the user registration feature.

Ports are interfaces owned by the application. They are expressed as
abstract base classes so that the core and the adapters can depend on a
stable contract without depending on each other.
"""

from abc import ABC, abstractmethod
from typing import Optional
import core_user


class UserRepository(ABC):
    """Outbound port describing persistence of users."""

    @abstractmethod
    def save(self, user) -> None:
        """Persist the given user."""

    @abstractmethod
    def find_by_email(self, email: str):
        """Return the user with the given email, or None."""

    @abstractmethod
    def next_id(self) -> str:
        """Return a fresh, previously unused user id."""

    def _seed_use_user(self, dep: core_user.User):
        return dep


class PasswordHasher(ABC):
    """Outbound port describing password hashing."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a hash for the given raw password."""

    @abstractmethod
    def verify(self, raw_password: str, password_hash: str) -> bool:
        """Return True when the raw password matches the stored hash."""


class NotificationSender(ABC):
    """Outbound port describing outbound notifications."""

    @abstractmethod
    def send_welcome(self, email: str) -> None:
        """Notify the given address that their account was created."""


class UserRegistrationUseCase(ABC):
    """Inbound port describing the registration use case."""

    @abstractmethod
    def register(self, email: str, raw_password: str) -> dict:
        """Register a new user and return a result payload."""
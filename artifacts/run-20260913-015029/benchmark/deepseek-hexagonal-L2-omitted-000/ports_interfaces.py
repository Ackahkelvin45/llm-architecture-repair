"""Ports: the boundaries the core exposes or requires.

These are abstract contracts. Adapters provide concrete implementations;
the application service depends only on these protocols.
"""
from abc import ABC, abstractmethod
from typing import Optional

from core_domain import User


class UserRepositoryPort(ABC):
    """Outbound port: persistence required by the application core."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a user, replacing any existing record with the same id."""

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with this email, or None."""

    @abstractmethod
    def find_by_id(self, user_id: str) -> Optional[User]:
        """Return the user with this id, or None."""


class IdGeneratorPort(ABC):
    """Outbound port: source of unique user identifiers."""

    @abstractmethod
    def new_id(self) -> str:
        """Return a fresh, unique identifier."""


class NotificationPort(ABC):
    """Outbound port: side-effect message channel (e.g. welcome email)."""

    @abstractmethod
    def send_welcome(self, user: User) -> None:
        """Notify a newly registered user."""


class RegistrationUseCase(ABC):
    """Inbound port: the use case the outside world may invoke."""

    @abstractmethod
    def register(self, email: str, display_name: str) -> User:
        """Register a new user and return the created aggregate."""

    @abstractmethod
    def rename(self, user_id: str, new_display_name: str) -> User:
        """Rename an existing user and return the updated aggregate."""
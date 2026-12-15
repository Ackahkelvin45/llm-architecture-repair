"""Domain layer port definitions for persistence.

These abstract contracts belong to the domain: they describe *what* the
business needs, not *how* it is implemented.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class DuplicateUserError(Exception):
    """Raised when attempting to store a user whose email already exists."""


class UserRepository(ABC):
    """Abstract persistence port for User aggregates."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""

    @abstractmethod
    def exists(self, email: str) -> bool:
        """Return True if a user with the given email is already stored."""
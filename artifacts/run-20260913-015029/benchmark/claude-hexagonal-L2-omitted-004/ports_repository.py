"""Port layer: abstract interface for user persistence.

Defines the contract that any persistence adapter must fulfil in order to be
plugged into the application core. This is a "driven" (secondary) port.
"""

from abc import ABC, abstractmethod
from core_domain import User


class UserRepositoryPort(ABC):
    """Abstract port describing user persistence operations.

    Any concrete adapter (SQL, NoSQL, in-memory, etc.) must implement this
    interface so the core service can remain independent of storage details.
    """

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> User:
        """Return a user by email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def all_users(self):
        """Return an iterable of all stored users."""
        raise NotImplementedError
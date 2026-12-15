"""Ports module: defines the persistence port (driven port).

Ports are abstract interfaces that the core application depends on. The
actual technology used to satisfy the port is provided by an adapter
implementation living in the adapters layer.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_domain import User


class UserRepositoryPort(ABC):
    """Abstract port describing how users are persisted and retrieved.

    Any concrete storage technology (SQL, NoSQL, in-memory, etc.) must
    implement this interface to be plugged into the application core.
    """

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user entity."""
        raise NotImplementedError
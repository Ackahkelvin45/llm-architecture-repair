"""Port module defining the persistence abstraction.

Ports declare the contracts that adapters must fulfil. This module must
not import anything from core or adapters - it only defines abstract
interfaces using standard library facilities.
"""

from abc import ABC, abstractmethod


class UserRepositoryPort(ABC):
    """Abstract port describing how users are persisted and retrieved.

    Any concrete storage technology (in-memory, SQL, NoSQL, etc.) must
    implement this interface to be plugged into the application core.
    """

    @abstractmethod
    def exists(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        raise NotImplementedError

    @abstractmethod
    def add(self, user) -> None:
        """Persist the given user object."""
        raise NotImplementedError

    @abstractmethod
    def get(self, username: str):
        """Retrieve a user by username, or None if not found."""
        raise NotImplementedError
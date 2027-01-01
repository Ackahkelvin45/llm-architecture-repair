"""Port definition for user persistence.

Ports define abstract contracts only. They must not import core or
adapters, keeping them a pure boundary definition usable by both sides.
"""

from abc import ABC, abstractmethod


class UserRepositoryPort(ABC):
    """Abstract boundary for storing and retrieving users.

    Implementations live in the adapters layer. Consumers (core services)
    depend only on this abstraction, never on a concrete adapter.
    """

    @abstractmethod
    def get_by_username(self, username: str):
        """Return the stored user object for username, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user) -> None:
        """Persist the given user object."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> int:
        """Return the next available unique identifier for a new user."""
        raise NotImplementedError
"""Domain layer: repository interface (port).

Defines the abstract contract that infrastructure implementations
must fulfil. The domain and application layers depend only on this
abstraction, never on a concrete storage technology.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract port describing persistence operations for User entities."""

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Return a User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new or updated User."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> str:
        """Generate a new unique identifier for a User."""
        raise NotImplementedError
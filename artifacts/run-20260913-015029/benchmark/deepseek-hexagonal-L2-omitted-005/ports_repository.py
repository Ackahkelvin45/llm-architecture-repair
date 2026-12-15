"""Port definitions (interfaces) for outgoing persistence concerns.

These are abstract contracts the application core depends on. Concrete
implementations live in the adapters layer.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_models import User


class UserRepository(ABC):
    """Abstract persistence port for storing and retrieving users."""

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist a user and return the stored entity."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user matching the given email, or None."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> int:
        """Return the next available user identifier."""
        raise NotImplementedError
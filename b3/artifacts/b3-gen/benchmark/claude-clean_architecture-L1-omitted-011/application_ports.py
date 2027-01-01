"""Application layer: abstract ports (interfaces) the use cases depend on.

These boundaries are implemented by the infrastructure layer, keeping the
application logic independent of concrete persistence details.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User, Email


class UserRepositoryPort(ABC):
    """Abstract repository contract for persisting and retrieving users."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: Email) -> Optional[User]:
        """Return a user matching the given email, or None."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Return a user matching the given username, or None."""
        raise NotImplementedError
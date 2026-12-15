"""Domain layer: repository interfaces (ports).

These abstract contracts are defined by the domain but implemented by the
infrastructure layer, respecting the Dependency Inversion Principle.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract repository port for persisting and retrieving User entities."""

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user matching the given email, or None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user entity."""
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, user_id: str) -> Optional[User]:
        """Return the user matching the given id, or None."""
        raise NotImplementedError
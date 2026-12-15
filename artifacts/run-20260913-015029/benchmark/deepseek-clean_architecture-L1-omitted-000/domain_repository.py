"""Domain layer: abstract port describing persistence needs of the domain."""
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """An abstract port for storing and retrieving User entities.

    The domain defines *what* it needs; the infrastructure layer decides
    *how* it is implemented (database, API, in-memory, ...).
    """

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""

    @abstractmethod
    def get_by_id(self, user_id: str) -> Optional[User]:
        """Return the user with the given id, or None if not found."""

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, or None if not found."""

    @abstractmethod
    def list_all(self) -> list:
        """Return every stored user."""
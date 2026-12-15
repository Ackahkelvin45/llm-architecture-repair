"""Domain layer: abstract repository contracts."""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence contract for users."""

    @abstractmethod
    def next_id(self) -> str:
        """Return a fresh identifier for a new user."""

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Retrieve a user by username, or None when absent."""

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Retrieve a user by email, or None when absent."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
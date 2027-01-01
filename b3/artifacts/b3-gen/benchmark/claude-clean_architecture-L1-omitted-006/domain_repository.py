"""Domain layer: repository port (interface) for User persistence.

The domain defines the contract that outer layers (infrastructure) must
fulfil. No concrete storage technology is referenced here.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepositoryPort(ABC):
    """Abstract port describing how Users are persisted and retrieved."""

    @abstractmethod
    def find_by_email(self, email_value: str) -> Optional[User]:
        """Return a User matching the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username_value: str) -> Optional[User]:
        """Return a User matching the given username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given User."""
        raise NotImplementedError
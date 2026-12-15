"""Repository interfaces defined by the domain layer."""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Email, User


class UserRepository(ABC):
    """Abstract persistence contract for User aggregates."""

    @abstractmethod
    def find_by_email(self, email: Email) -> Optional[User]:
        """Return a user with the given email or None."""

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist a user and return the stored representation."""
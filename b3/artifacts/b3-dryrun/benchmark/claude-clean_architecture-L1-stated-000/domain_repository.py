"""Domain-level repository abstraction for user persistence."""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User, EmailAddress


class UserRepository(ABC):
    """Abstract contract that any user persistence adapter must fulfil."""

    @abstractmethod
    def get_by_email(self, email: EmailAddress) -> Optional[User]:
        """Return the user matching the given email, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user entity."""
        raise NotImplementedError

    @abstractmethod
    def exists_by_email(self, email: EmailAddress) -> bool:
        """Return True if a user with the given email already exists."""
        raise NotImplementedError
"""Domain layer: repository abstraction (a port).

Defines the contract the application layer relies on to persist and
retrieve ``User`` entities, without knowing anything about the concrete
storage technology. Depends only on domain_entity.
"""

from abc import ABC, abstractmethod

from domain_entity import User, Email


class UserRepository(ABC):
    """Abstract port describing persistence operations for ``User``.

    Concrete implementations live in the infrastructure layer.
    """

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def exists_by_email(self, email: Email) -> bool:
        """Return True if a user with the given email is already stored."""
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: Email) -> User:
        """Retrieve a stored user by email, or raise KeyError if absent."""
        raise NotImplementedError
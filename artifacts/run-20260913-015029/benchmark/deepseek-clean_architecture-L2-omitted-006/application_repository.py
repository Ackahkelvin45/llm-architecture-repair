"""Repository port (interface) defined by the application layer.

The application depends on this abstraction; the infrastructure layer
provides the concrete implementation.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Abstract storage port for user entities."""

    @abstractmethod
    def find_by_email(self, email: str) -> User | None:
        """Return the user with the given email, or None if absent."""

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist a new user and return it with an assigned id."""

    @abstractmethod
    def next_id(self) -> int:
        """Return the next available user id."""
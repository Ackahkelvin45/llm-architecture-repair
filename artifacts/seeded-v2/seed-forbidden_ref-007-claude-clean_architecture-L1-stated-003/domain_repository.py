"""Domain layer: repository abstraction (port) for User persistence."""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence port for User entities.

    Concrete infrastructure implementations must fulfil this contract
    so that the application layer can remain independent of storage
    technology details.
    """

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return the User with the given email, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given User instance."""
        raise NotImplementedError

    @abstractmethod
    def next_identity(self) -> int:
        """Generate and return a new unique identifier for a User."""
        raise NotImplementedError
"""Domain layer: repository port (interface) definitions.

These abstract classes define the contracts that outer layers
(infrastructure) must fulfil, following the Dependency Inversion
Principle central to Clean Architecture.
"""

from abc import ABC, abstractmethod

from domain_entity import User, Email, UserId


class UserRepository(ABC):
    """Abstract persistence port for User entities.

    The application layer depends on this interface, never on a
    concrete database implementation.
    """

    @abstractmethod
    def next_id(self) -> UserId:
        """Generate a new unique UserId."""
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: Email):
        """Return the User with the given email, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError
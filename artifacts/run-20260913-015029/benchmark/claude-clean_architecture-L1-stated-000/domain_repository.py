"""Domain layer: repository abstraction (port) for user persistence.

Defining the interface in the domain layer keeps the domain independent
of any concrete storage technology, while still allowing outer layers
(application, infrastructure) to depend inward on this abstraction.
"""

from abc import ABC, abstractmethod
from domain_entity import User, Email


class DuplicateUserError(Exception):
    """Raised when attempting to register a user whose email already exists."""


class UserRepository(ABC):
    """Abstract repository interface (port) for User persistence.

    Concrete implementations live in the infrastructure layer.
    """

    @abstractmethod
    def find_by_email(self, email: Email):
        """Return the User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist a new User and return the stored instance."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> int:
        """Generate the next unique identifier for a new User."""
        raise NotImplementedError
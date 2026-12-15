"""Ports layer: abstract interfaces (boundaries) that the application core
depends on. Adapters must implement these interfaces to plug into the core.
"""

from abc import ABC, abstractmethod
from core_domain import User


class UserRepositoryPort(ABC):
    """Port describing persistence operations required for User entities.

    Any concrete storage technology (SQL, NoSQL, in-memory, etc.) must
    implement this interface to be usable by the application core.
    """

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def get_by_username(self, username: str) -> User:
        """Retrieve a user by username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def exists(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Port describing outbound notification capability.

    Concrete adapters (email, SMS, console, message queue, etc.) implement
    this interface so the core can notify users without knowing the
    delivery mechanism.
    """

    @abstractmethod
    def notify(self, recipient_email: str, message: str) -> None:
        """Send a notification message to the given recipient."""
        raise NotImplementedError
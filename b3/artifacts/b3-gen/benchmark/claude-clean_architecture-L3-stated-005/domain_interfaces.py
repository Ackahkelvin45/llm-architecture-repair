"""Domain ports (interfaces) that outer layers must implement.

Keeping these in the domain layer ensures the business rules depend only
on abstractions, never on concrete infrastructure details.
"""

from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Port describing persistence operations required for User entities.

    No external-layer imports are allowed here; this is a pure domain port.
    """

    @abstractmethod
    def find_by_email(self, email: str):
        """Return a User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given User."""
        raise NotImplementedError


class NotificationGateway(ABC):
    """Port describing an external notification mechanism (e.g. email).

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, user: User) -> None:
        """Send a welcome notification to the given user."""
        raise NotImplementedError
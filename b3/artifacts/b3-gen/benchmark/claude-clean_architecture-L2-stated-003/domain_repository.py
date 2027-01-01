from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence port for User aggregates.

    Defined in the domain layer so that application code can depend on
    an interface rather than a concrete infrastructure implementation.

    properties: none
    """

    @abstractmethod
    def find_by_email(self, email: str) -> User | None:
        """Return a user matching the given email, if any."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError


class NotificationGateway(ABC):
    """Abstract port for sending notifications to an external system.

    This represents an integration boundary (e.g. email/SMS provider)
    that is external to the core domain logic.

    properties: external
    """

    @abstractmethod
    def send_welcome_message(self, user: User) -> None:
        """Send a welcome notification to the newly registered user."""
        raise NotImplementedError
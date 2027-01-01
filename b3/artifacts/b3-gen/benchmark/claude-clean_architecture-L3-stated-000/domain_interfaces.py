from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence port (interface) for user data.

    Defined in the domain layer so inward code depends only on this
    abstraction; concrete storage is provided by infrastructure adapters.

    properties: none
    """

    @abstractmethod
    def find_by_email(self, email: str) -> User:
        """Return the user matching the given email, or None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError


class NotificationGateway(ABC):
    """Abstract integration gateway used to notify users through an
    external channel (e.g. an email provider).

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, email: str) -> None:
        """Send a welcome notification to the given email address."""
        raise NotImplementedError
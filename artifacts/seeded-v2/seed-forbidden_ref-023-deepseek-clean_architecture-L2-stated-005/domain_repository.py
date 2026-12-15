"""Domain layer: persistence and notification contracts, defined inward."""

from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Port describing how the domain stores users, implemented outside.

    properties: transactional
    """

    @abstractmethod
    def add(self, username: str, email: str) -> User:
        """Persist a new user and return the stored entity."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> User | None:
        """Return the user with the given email, or None."""
        raise NotImplementedError


class WelcomeNotifier(ABC):
    """Port for outbound welcome notifications.

    properties: external
    """

    @abstractmethod
    def send_welcome(self, user: User) -> None:
        """Send a welcome message to the newly registered user."""
        raise NotImplementedError
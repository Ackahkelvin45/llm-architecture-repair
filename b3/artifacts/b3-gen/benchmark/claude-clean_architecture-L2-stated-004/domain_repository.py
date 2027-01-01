"""Domain-level interfaces (ports) for the user registration feature.

These abstract classes define contracts that outer layers must implement.
Keeping them in the domain lets the application layer depend only on
abstractions that "point inward", satisfying the Dependency Rule.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence port for User entities.

    This interface is defined inward (in the domain layer) so that the
    application layer can depend on it without ever importing concrete
    infrastructure code.
    """

    @abstractmethod
    def find_by_email(self, email: str):
        """Return a User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError


class EmailGateway(ABC):
    """Abstract gateway representing an external email-sending system.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, email: str, username: str) -> None:
        """Send a welcome email to a newly registered user."""
        raise NotImplementedError
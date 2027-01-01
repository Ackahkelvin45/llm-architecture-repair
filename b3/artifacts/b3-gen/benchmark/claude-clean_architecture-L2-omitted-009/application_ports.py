"""Application layer: ports (interfaces) that the use cases depend on.

These abstract classes define contracts that infrastructure adapters
must fulfil. The application layer never imports infrastructure code;
infrastructure imports application instead, keeping dependencies
pointing inward as required by Clean Architecture.
"""

from abc import ABC, abstractmethod


class UserRepository(ABC):
    """Abstract persistence port for User entities."""

    @abstractmethod
    def find_by_email(self, email_value):
        """Return a User with the given email value, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user):
        """Persist the given User entity and return it."""
        raise NotImplementedError

    @abstractmethod
    def next_identity(self):
        """Generate and return a new unique user identifier."""
        raise NotImplementedError


class NotificationGateway(ABC):
    """Abstract port for sending notifications to users."""

    @abstractmethod
    def send_welcome_message(self, email_value):
        """Send a welcome notification to the given email address."""
        raise NotImplementedError
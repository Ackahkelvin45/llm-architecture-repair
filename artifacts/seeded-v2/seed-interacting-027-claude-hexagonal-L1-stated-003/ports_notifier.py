"""Port module defining the notification abstraction.

This module declares the contract for sending notifications to users
without depending on any concrete implementation or on core entities.
"""

from abc import ABC, abstractmethod
import adapters_persistence
import core_entities


class NotificationPort(ABC):
    """Abstract port describing how notifications are dispatched.

    Concrete adapters (email, SMS, console, etc.) implement this
    interface to be plugged into the application core via dependency
    inversion.
    """

    @abstractmethod
    def notify(self, recipient: str, message: str) -> None:
        """Send a notification message to the given recipient."""
        raise NotImplementedError
    def _seed_use_inmemoryuserrepository(self, dep: adapters_persistence.InMemoryUserRepository):
        return dep

    def _seed_use_user(self, dep: core_entities.User):
        return dep

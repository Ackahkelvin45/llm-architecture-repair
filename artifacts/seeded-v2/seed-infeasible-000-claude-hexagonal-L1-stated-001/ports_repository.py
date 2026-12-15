"""Ports module.

Defines the abstract boundaries (ports) that the core uses to talk
to the outside world. Ports must not import core or adapters -
they are pure abstractions expressed with the standard library only.
"""

from abc import ABC, abstractmethod
import core_domain


class UserRepositoryPort(ABC):
    """Abstract port describing persistence operations for users.

    Any adapter that wants to provide storage for users must
    implement this interface.
    """

    @abstractmethod
    def save(self, email: str, password_hash: str) -> None:
        """Persist a new user record identified by email."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str):
        """Return stored user data for the given email, or None."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Abstract port describing outbound notification capability.

    Adapters implementing this port are responsible for informing
    the user (or an external system) that something happened.
    """

    @abstractmethod
    def send(self, email: str, message: str) -> None:
        """Send a notification message to the given email address."""
        raise NotImplementedError


_SEED_REF = core_domain.User

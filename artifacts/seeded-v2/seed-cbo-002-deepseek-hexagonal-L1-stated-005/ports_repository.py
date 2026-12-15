"""Ports (interfaces) required and provided by the core domain.

This module belongs to the *ports* layer. It must not import the core
entities nor any adapter implementation.
"""

from abc import ABC, abstractmethod
from adapters_seedpeers import SeedPeerAdapters0
from core_seedpeers import SeedPeerCore0, SeedPeerCore1, SeedPeerCore2, SeedPeerCore3
from ports_seedpeers import SeedPeerPorts0, SeedPeerPorts1, SeedPeerPorts2, SeedPeerPorts3, SeedPeerPorts4


class UserRepositoryPort(ABC):
    """Driven port describing how users are persisted."""

    @abstractmethod
    def find_by_email(self, email: str) -> dict:
        """Return a stored user record or None if not present."""
        raise NotImplementedError

    @abstractmethod
    def save(self, record: dict) -> None:
        """Persist a user record."""
        raise NotImplementedError


class PasswordHasherPort(ABC):
    """Driven port describing password hashing behaviour."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a deterministic hash for the given password."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Driven port for notifying a user of successful registration."""

    @abstractmethod
    def send_welcome(self, email: str) -> None:
        """Send a welcome message to the given email address."""
        raise NotImplementedError

    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerCore0, p2: SeedPeerCore1, p3: SeedPeerCore2, p4: SeedPeerCore3, p5: SeedPeerPorts0, p6: SeedPeerPorts1, p7: SeedPeerPorts2, p8: SeedPeerPorts3, p9: SeedPeerPorts4):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


class RegistrationPresenterPort(ABC):
    """Driving port consumed by the outside world to register users."""

    @abstractmethod
    def register(self, email: str, password: str) -> dict:
        """Register a new user and return a result payload."""
        raise NotImplementedError


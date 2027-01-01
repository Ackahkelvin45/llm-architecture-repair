"""Application layer: port (interface) definitions.

These abstract classes define the boundaries the application layer
depends on. Concrete implementations live in the infrastructure layer
and are injected at composition time (Dependency Inversion Principle).
"""

from abc import ABC, abstractmethod


class UserRepositoryPort(ABC):
    """Abstract contract for persisting and retrieving User entities."""

    @abstractmethod
    def find_by_email(self, email):
        """Return a User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user):
        """Persist the given User entity and return it."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self):
        """Generate and return a new unique identifier for a User."""
        raise NotImplementedError


class PasswordHasherPort(ABC):
    """Abstract contract for hashing raw passwords."""

    @abstractmethod
    def hash(self, raw_password):
        """Return a hashed representation of the raw password."""
        raise NotImplementedError
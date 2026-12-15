"""Domain layer: core entities and repository interfaces.

This module has no outward dependencies. It defines the User entity,
the repository interface used to persist it, and domain-level errors.
"""

from abc import ABC, abstractmethod
from typing import Optional


class DuplicateUserError(Exception):
    """Raised when attempting to register a user that already exists."""
    pass


class User:
    """Represents a registered user of the system.

    properties: entity
    """

    def __init__(self, email: str, name: str):
        if not email or "@" not in email:
            raise ValueError("Invalid email address")
        if not name:
            raise ValueError("Name must not be empty")
        self.email = email
        self.name = name

    def __repr__(self):
        return f"User(email={self.email!r}, name={self.name!r})"


class UserRepository(ABC):
    """Abstract repository interface for persisting User entities.

    This interface belongs to the domain layer. Concrete implementations
    live in the infrastructure layer and are injected inward.
    """

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError
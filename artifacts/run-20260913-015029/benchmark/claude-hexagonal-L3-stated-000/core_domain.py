"""Core domain module.

Contains the domain entities and the repository interface that the
core layer depends on. This interface is defined in the core so that
adapters can implement it without needing to import the ports layer.
"""

from abc import ABC, abstractmethod


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user whose email already exists."""


class User:
    """Domain entity representing a registered user.

    properties: entity
    """

    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email

    def __repr__(self):
        return f"User(name={self.name!r}, email={self.email!r})"


class UserRepositoryInterface(ABC):
    """Core-defined interface for user persistence.

    Adapters that need to store users implement this interface directly,
    without depending on the ports layer.

    properties: interface
    """

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def exists(self, email: str) -> bool:
        """Check whether a user with the given email already exists."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str):
        """Retrieve a user by email, or None if not found."""
        raise NotImplementedError
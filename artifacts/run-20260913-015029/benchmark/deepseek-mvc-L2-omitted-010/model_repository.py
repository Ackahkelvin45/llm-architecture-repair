"""Repository abstraction plus in-memory persistence for User entities."""

from abc import ABC, abstractmethod
from typing import Dict, Optional

from model_entity import User


class UserRepository(ABC):
    """Abstract contract for storing and retrieving users."""

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[User]:
        """Return the user matching the username, or None."""

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Return the user matching the email, or None."""


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the user repository."""

    def __init__(self) -> None:
        self._by_id: Dict[str, User] = {}
        self._by_username: Dict[str, User] = {}
        self._by_email: Dict[str, User] = {}

    def add(self, user: User) -> None:
        self._by_id[user.user_id] = user
        self._by_username[user.username] = user
        self._by_email[user.email] = user

    def get_by_username(self, username: str) -> Optional[User]:
        return self._by_username.get(username)

    def get_by_email(self, email: str) -> Optional[User]:
        return self._by_email.get(email)
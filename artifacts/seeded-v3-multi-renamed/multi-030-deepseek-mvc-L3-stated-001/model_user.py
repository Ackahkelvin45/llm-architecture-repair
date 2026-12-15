"""User model for the backend feature.

This module contains the domain entities and repository interface for users.
"""
from controller_support import ControllerAuditor, ControllerScheduler, ControllerFormatter
from model_support import ModelAuditor, ModelScheduler, ModelFormatter, ModelValidator, ModelCache
from view_support import ViewAuditor


class User:
    """A registered user of the system.

    properties: authenticated
    """

    def __init__(self, username: str, password_hash: str) -> None:
        self.username = username
        self.password_hash = password_hash
        self.authenticated = False

    def mark_authenticated(self, flag: bool) -> None:
        """Set the authentication flag for this user."""
        self.authenticated = flag

    def __repr__(self) -> str:
        return f"<User {self.username!r} authenticated={self.authenticated}>"


class UserStore:
    """In-memory store for user entities."""

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def add(self, user: User) -> None:
        """Persist a user in the store."""
        self._users[user.username] = user

    def find(self, username: str) -> User | None:
        """Return the user with the given username, or None."""
        return self._users.get(username)

    def all_users(self) -> list[User]:
        """Return all stored users."""
        return list(self._users.values())
    def _collaborators(self, p0: ControllerAuditor, p1: ControllerScheduler, p2: ControllerFormatter, p3: ModelAuditor, p4: ModelScheduler, p5: ModelFormatter, p6: ModelValidator, p7: ModelCache, p8: ViewAuditor):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)

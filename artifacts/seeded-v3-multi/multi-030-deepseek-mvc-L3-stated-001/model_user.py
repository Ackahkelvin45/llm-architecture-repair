"""User model for the backend feature.

This module contains the domain entities and repository interface for users.
"""
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4
from view_seedpeers import SeedPeerView0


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
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerModel0, p4: SeedPeerModel1, p5: SeedPeerModel2, p6: SeedPeerModel3, p7: SeedPeerModel4, p8: SeedPeerView0):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)

"""Model layer: domain entities and persistence-facing logic."""

from __future__ import annotations


class User:
    """A registered user of the system.

    properties: authenticated
    """

    def __init__(self, user_id: str, username: str, password_hash: str) -> None:
        self.user_id = user_id
        self.username = username
        self._password_hash = password_hash
        self._authenticated = False

    @property
    def authenticated(self) -> bool:
        return self._authenticated

    def hash_password(self) -> str:
        """Return the stored password hash (simple, stdlib-only substitute)."""
        return self._password_hash

    def verify_password(self, candidate_hash: str) -> bool:
        return candidate_hash == self._password_hash

    def mark_authenticated(self, value: bool) -> None:
        self._authenticated = value


class UserRepository:
    """In-memory store for User entities (model-side persistence)."""

    def __init__(self) -> None:
        self._users_by_name: dict[str, User] = {}
        self._next_id = 1

    def add(self, username: str, password_hash: str) -> User:
        user = User(
            user_id=str(self._next_id),
            username=username,
            password_hash=password_hash,
        )
        self._users_by_name[username] = user
        self._next_id += 1
        return user

    def find_by_username(self, username: str) -> User | None:
        return self._users_by_name.get(username)
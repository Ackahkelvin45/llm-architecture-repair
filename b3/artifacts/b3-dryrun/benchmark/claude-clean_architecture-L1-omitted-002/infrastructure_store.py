import hashlib
from typing import Dict, Optional

from domain_entity import User, Email
from application_service import UserRepository, PasswordHasher


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of the UserRepository port, useful for tests/demo."""

    def __init__(self):
        self._users_by_id: Dict[int, User] = {}
        self._next_id = 1

    def find_by_email(self, email: Email) -> Optional[User]:
        for user in self._users_by_id.values():
            if user.email == email:
                return user
        return None

    def save(self, user: User) -> User:
        self._users_by_id[user.user_id] = user
        return user

    def next_identity(self) -> int:
        identity = self._next_id
        self._next_id += 1
        return identity


class Sha256PasswordHasher(PasswordHasher):
    """Password hasher implementation using SHA-256 with a static salt."""

    _SALT = "clean-architecture-demo-salt"

    def hash(self, raw_password: str) -> str:
        salted = f"{self._SALT}:{raw_password}".encode("utf-8")
        return hashlib.sha256(salted).hexdigest()
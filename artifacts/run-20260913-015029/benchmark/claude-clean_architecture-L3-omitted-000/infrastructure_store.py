"""Infrastructure layer: concrete implementations of the ports declared
in the domain layer (repositories, hashers, etc.).

These classes are the "outer" details of Clean Architecture: they may
be swapped out (e.g. for a real database) without affecting inner
layers, since they conform to the abstract interfaces defined there.
"""

import hashlib
import itertools
from typing import Dict, Optional

from domain_entity import User, UserRepository, PasswordHasher


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of `UserRepository`.

    Stores users in a plain dict, useful for tests or demos. A real
    deployment could replace this with a SQL/NoSQL-backed repository
    while keeping the same interface.
    """

    def __init__(self) -> None:
        self._users_by_username: Dict[str, User] = {}
        self._id_counter = itertools.count(1)

    def find_by_username(self, username: str) -> Optional[User]:
        return self._users_by_username.get(username)

    def save(self, user: User) -> None:
        self._users_by_username[user.username] = user

    def next_identity(self) -> str:
        return f"user-{next(self._id_counter)}"


class Sha256PasswordHasher(PasswordHasher):
    """A `PasswordHasher` implementation based on SHA-256.

    Not meant for production security use (a real system should use a
    salted, slow hash like bcrypt/argon2), but it fulfils the port
    contract using only the standard library.
    """

    def hash(self, raw_password: str) -> str:
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()
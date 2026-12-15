"""Infrastructure layer: concrete adapter implementing the domain's
repository port using a simple in-memory data store.

This module depends on the domain layer's interfaces, but the domain
layer never depends on this module (dependency inversion).
"""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A UserRepository implementation backed by a Python dict.

    Suitable for tests and demos; a real system might swap this for a
    SQL- or NoSQL-backed implementation without changing any other layer.
    """

    def __init__(self):
        self._storage: Dict[str, User] = {}

    def get_by_email(self, email: str) -> Optional[User]:
        return self._storage.get(email)

    def save(self, user: User) -> None:
        self._storage[user.email.value] = user


class SimplePasswordHasher:
    """Infrastructure utility that hashes passwords.

    Uses a trivial reversible-looking scheme purely for demonstration;
    a production system would use a real cryptographic hash (e.g. bcrypt).
    """

    @staticmethod
    def hash(raw_password: str) -> str:
        return "hashed$" + raw_password[::-1]

    @staticmethod
    def verify(raw_password: str, hashed: str) -> bool:
        return SimplePasswordHasher.hash(raw_password) == hashed
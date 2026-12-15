"""Adapters module - in-memory repository.

Implements the UserRepositoryPort using a simple dict as storage.
Adapters are allowed to depend on both core and ports.
"""

from ports_repository import UserRepositoryPort
from core_domain import User


class InMemoryUserRepository(UserRepositoryPort):
    """A volatile, process-local implementation of UserRepositoryPort.

    Useful for tests and demos; data is lost when the process ends.
    """

    def __init__(self):
        self._storage = {}

    def save(self, email: str, password_hash: str) -> None:
        self._storage[email] = User(email=email, password_hash=password_hash)

    def find_by_email(self, email: str):
        return self._storage.get(email)
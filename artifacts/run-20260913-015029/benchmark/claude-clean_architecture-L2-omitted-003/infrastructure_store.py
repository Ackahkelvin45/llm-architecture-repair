"""Infrastructure layer: concrete adapters implementing domain ports.

This module depends on the domain layer's abstractions and provides a
real (in this case in-memory) implementation suitable for demos/tests.
A real deployment could replace this with a SQL/NoSQL-backed adapter
without touching the domain or application layers.
"""

from threading import Lock

from domain_entity import User, Email, UserRepository


class InMemoryUserRepository(UserRepository):
    """A thread-safe, in-memory implementation of the UserRepository port.

    Stores users in a dictionary keyed by email address. Suitable for
    testing and demonstration; a production system would swap this for
    a database-backed repository implementing the same interface.
    """

    def __init__(self):
        self._users_by_email = {}
        self._lock = Lock()
        self._id_counter = 0

    def find_by_email(self, email: Email):
        with self._lock:
            return self._users_by_email.get(email.address)

    def save(self, user: User) -> User:
        with self._lock:
            self._users_by_email[user.email.address] = user
            return user

    def next_id(self) -> int:
        with self._lock:
            self._id_counter += 1
            return self._id_counter

    def all_users(self):
        """Extra helper (not part of the port) useful for diagnostics."""
        with self._lock:
            return list(self._users_by_email.values())
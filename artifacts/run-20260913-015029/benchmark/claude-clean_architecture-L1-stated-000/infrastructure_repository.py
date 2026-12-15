"""Infrastructure layer: concrete persistence adapter.

Implements the UserRepository port defined in the domain layer using a
simple in-memory store. Infrastructure is allowed to depend inward on
the domain layer.
"""

from domain_entity import User, Email
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of the UserRepository port.

    Suitable for tests and demos; not persistent across process
    restarts.
    """

    def __init__(self):
        self._users_by_email = {}
        self._next_id_counter = 1

    def find_by_email(self, email: Email):
        """Return the stored User with the given email, or None."""
        return self._users_by_email.get(email.value)

    def save(self, user: User) -> User:
        """Store the given User, keyed by its email address."""
        self._users_by_email[user.email.value] = user
        return user

    def next_id(self) -> int:
        """Return a new sequential integer identifier."""
        current = self._next_id_counter
        self._next_id_counter += 1
        return current
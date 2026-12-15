"""Infrastructure adapter implementing the UserRepository port.

This module contains the concrete, in-memory persistence mechanism. It
imports the application gateway interface, which it implements, but it is
never imported by the domain or application layers.
"""

from typing import Dict, Optional

from application_gateway import UserRepository
from domain_entity import User


class InMemoryUserStore(UserRepository):
    """A simple in-memory implementation of the UserRepository port.

    Suitable for tests and demonstrations. It stores users in a dict
    keyed by email and tracks the next available identifier.
    """

    def __init__(self) -> None:
        self._users_by_email: Dict[str, User] = {}
        self._next_user_id = 1

    def find_by_email(self, email: str) -> Optional[User]:
        """Return the stored user with the given email, if any."""
        return self._users_by_email.get(email)

    def save(self, user: User) -> User:
        """Store the user, replacing any existing entry for its email."""
        self._users_by_email[user.email] = user
        return user

    def next_id(self) -> int:
        """Return the next unique user id and advance the counter."""
        user_id = self._next_user_id
        self._next_user_id += 1
        return user_id
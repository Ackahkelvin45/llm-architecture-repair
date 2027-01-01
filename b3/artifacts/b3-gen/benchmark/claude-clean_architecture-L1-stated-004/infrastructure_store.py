"""Infrastructure layer: in-memory persistence adapter for User entities.

Implements the UserRepository contract defined in the domain layer using a
simple in-process dictionary. A real deployment would swap this module out
for one backed by a database, without touching domain or application code.
"""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """Concrete UserRepository implementation backed by in-memory dictionaries.

    Suitable for tests and demos; not persistent across process restarts.
    """

    def __init__(self):
        self._by_id: Dict[str, User] = {}
        self._by_username: Dict[str, User] = {}
        self._emails: set = set()

    def add(self, user: User) -> None:
        """Store the user, indexing it by id, username and email."""
        self._by_id[user.id] = user
        self._by_username[user.username] = user
        self._emails.add(user.email.value)

    def get_by_username(self, username: str) -> Optional[User]:
        """Return the user registered under the given username, if any."""
        return self._by_username.get(username)

    def exists_with_email(self, email_value: str) -> bool:
        """Return True if a user with this normalized email is already stored."""
        return email_value in self._emails
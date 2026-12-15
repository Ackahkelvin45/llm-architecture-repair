"""Infrastructure layer: concrete adapters implementing domain ports.

Here we provide an in-memory persistence implementation of the
UserRepository interface defined in the domain layer.
"""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """Concrete repository storing User entities in a process-local dict.

    This stands in for a real database adapter (SQL, NoSQL, etc.) while
    satisfying the same contract required by the application layer.
    """

    def __init__(self):
        self._by_id: Dict[str, User] = {}
        self._by_email: Dict[str, str] = {}  # email -> user_id

    def find_by_email(self, email: str) -> Optional[User]:
        user_id = self._by_email.get(email)
        if user_id is None:
            return None
        return self._by_id.get(user_id)

    def find_by_id(self, user_id: str) -> Optional[User]:
        return self._by_id.get(user_id)

    def save(self, user: User) -> None:
        self._by_id[user.user_id] = user
        self._by_email[str(user.email)] = user.user_id
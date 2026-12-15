"""Infrastructure layer: in-memory persistence adapter for the user port."""

from typing import Dict, Optional

from domain_entity import User
from domain_gateway import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """Adapter that stores users in a process-local dictionary.

    properties: transactional
    """

    def __init__(self) -> None:
        self._by_id: Dict[str, User] = {}
        self._by_email: Dict[str, str] = {}

    def find_by_email(self, email_value: str) -> Optional[User]:
        """Look up a user id by email, then fetch the entity."""
        user_id = self._by_email.get(email_value)
        if user_id is None:
            return None
        return self._by_id.get(user_id)

    def save(self, user: User) -> None:
        """Store the user, updating the email index."""
        self._by_id[user.user_id] = user
        self._by_email[user.email.value] = user.user_id
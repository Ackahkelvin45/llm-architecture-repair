"""Infrastructure layer: in-memory persistence adapter for users."""

from typing import Dict, Optional

from domain_entity import User, EmailAddress
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A volatile, dictionary-backed implementation of UserRepository."""

    def __init__(self):
        self._users_by_email: Dict[str, User] = {}

    def get_by_email(self, email: EmailAddress) -> Optional[User]:
        """Look up a stored user by normalized email string."""
        return self._users_by_email.get(email.value)

    def save(self, user: User) -> None:
        """Store or overwrite the user, keyed by its email address."""
        self._users_by_email[user.email.value] = user

    def exists_by_email(self, email: EmailAddress) -> bool:
        """Check membership without retrieving the full entity."""
        return email.value in self._users_by_email
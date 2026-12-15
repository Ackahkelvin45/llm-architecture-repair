"""Driven adapters: in-memory persistence and console notifications."""

from typing import Dict, Optional

from core_models import Email, User
from ports_repositories import NotificationPort, UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """In-memory implementation of the user repository port."""

    def __init__(self) -> None:
        self._by_email: Dict[str, User] = {}
        self._next_id = 1

    def find_by_email(self, email: Email) -> Optional[User]:
        """Look up a user by email in the in-memory store."""
        return self._by_email.get(email.value)

    def save(self, user: User) -> User:
        """Assign an id if needed and store the user in memory."""
        if user.user_id is None:
            user.user_id = self._next_id
            self._next_id += 1
        self._by_email[user.email.value] = user
        return user


class ConsoleNotificationAdapter(NotificationPort):
    """Notification adapter that prints welcome messages to stdout."""

    def send_welcome(self, user: User) -> None:
        """Print a welcome line addressed to the given user."""
        print(f"[welcome] Hello {user.name}, your account ({user.email}) is ready.")
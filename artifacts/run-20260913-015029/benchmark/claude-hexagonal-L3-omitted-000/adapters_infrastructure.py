"""Adapters module: driven (secondary) adapters implementing the ports.

These adapters plug concrete technologies into the application core by
implementing the abstract ports defined in the ports layer. Here we use
simple in-memory and console-based implementations for demonstration.
"""

from typing import Dict, Optional

from core_domain import User
from ports_repository import UserRepositoryPort
from ports_notification import NotificationPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory implementation of the UserRepositoryPort.

    Useful for tests and demos; in a real system this would be replaced
    by an adapter talking to a real database.
    """

    def __init__(self):
        self._users_by_email: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(email)

    def save(self, user: User) -> None:
        self._users_by_email[user.email] = user


class ConsoleNotificationAdapter(NotificationPort):
    """A notification adapter that prints welcome messages to the console.

    In production, this could be replaced by an adapter sending real
    emails or push notifications, without changing the core logic.
    """

    def send_welcome(self, user: User) -> None:
        print(f"[Notification] Welcome, {user.display_name}! "
              f"Your account ({user.email}) has been created.")
"""Adapters module - persistence.

Provides a concrete in-memory implementation of the UserRepositoryPort.
This adapter fulfills the contract defined in the ports layer and may
freely depend on both core (for entity types) and ports (for the
interface it implements).
"""

from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory storage adapter for User entities.

    Useful for tests and demos; a real deployment might swap this for a
    SQL or NoSQL backed adapter without touching the core or ports.
    """

    def __init__(self):
        self._users_by_username = {}
        self._emails = set()

    def save(self, user) -> None:
        self._users_by_username[user.username] = user
        self._emails.add(user.email)

    def find_by_username(self, username: str):
        return self._users_by_username.get(username)

    def exists_by_email(self, email: str) -> bool:
        return email in self._emails


class ConsoleNotificationAdapter:
    """A simple adapter that 'notifies' by printing to the console.

    Implements the NotificationPort contract implicitly (duck-typed here
    for brevity, but structurally compatible with ports_repository.NotificationPort).
    """

    def notify_registration(self, user) -> None:
        print(f"[notification] Welcome email queued for {user.email}")
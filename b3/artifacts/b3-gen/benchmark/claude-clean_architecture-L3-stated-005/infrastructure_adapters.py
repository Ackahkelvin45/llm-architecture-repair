"""Infrastructure layer: concrete adapters implementing domain ports."""

from domain_entity import User
from domain_interfaces import UserRepository, NotificationGateway


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the UserRepository port.

    Suitable for tests or lightweight deployments; persists data in a dict.
    """

    def __init__(self):
        self._store = {}

    def find_by_email(self, email: str):
        return self._store.get(email)

    def save(self, user: User) -> None:
        self._store[user.email] = user


class ConsoleEmailGateway(NotificationGateway):
    """An adapter that simulates sending an email by printing to stdout.

    Represents an integration with an external mail provider.
    """

    def send_welcome_email(self, user: User) -> None:
        print(f"[email] Welcome {user.name} <{user.email}>!")
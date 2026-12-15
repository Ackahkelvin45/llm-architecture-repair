from domain_entity import User
from domain_interfaces import UserRepository, NotificationGateway


class InMemoryUserRepository(UserRepository):
    """
    Simple in-memory persistence adapter implementing the
    UserRepository domain interface. Suitable for tests and demos.
    """

    def __init__(self):
        self._storage = {}

    def save(self, user: User) -> None:
        self._storage[user.email] = user

    def find_by_email(self, email: str) -> User:
        if email not in self._storage:
            raise KeyError(email)
        return self._storage[email]


class EmailNotifier(NotificationGateway):
    """
    Sends welcome emails to newly registered users through a simulated
    external SMTP delivery channel.

    properties: external
    """

    def send_welcome_email(self, user: User) -> None:
        print(f"Sending welcome email to {user.email} ({user.name})")
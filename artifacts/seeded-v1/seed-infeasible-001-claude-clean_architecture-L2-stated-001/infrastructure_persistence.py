"""Infrastructure layer: concrete adapters implementing domain ports."""

from domain_entity import User
from domain_repository import UserRepository, NotificationGateway


class InMemoryUserRepository(UserRepository):
    """Concrete in-memory implementation of the UserRepository port.

    properties: persistence
    """

    def __init__(self):
        self._users = {}

    def get_by_email(self, email: str):
        return self._users.get(email)

    def save(self, user: User) -> None:
        self._users[user.email] = user


class EmailNotificationGateway(NotificationGateway):
    """Adapter that sends welcome messages through an external email provider.

    properties: external
    """

    def __init__(self):
        self._sent_log = []

    def send_welcome_message(self, user: User) -> None:
        message = f"Welcome {user.username}, your account has been created!"
        self._sent_log.append((user.email, message))
        print(f"[EmailNotificationGateway] Sending to {user.email}: {message}")
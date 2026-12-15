"""
Infrastructure layer: in-memory adapter implementing the repository port and
an external notification adapter implementing the domain gateway.
"""

from domain_entity import User
from domain_gateway import NotificationGateway
from application_repository import UserRepository


class InMemoryUserStore(UserRepository):
    """In-memory persistence adapter for users."""

    def __init__(self):
        self._by_email = {}
        self._by_id = {}

    def find_by_email(self, email: str):
        return self._by_email.get(email)

    def save(self, user: User) -> None:
        self._by_email[str(user.email)] = user
        self._by_id[user.user_id] = user

    def find_by_id(self, user_id: str):
        return self._by_id.get(user_id)


class LoggingNotificationGateway(NotificationGateway):
    """External notification adapter that logs welcome messages."""

    def __init__(self):
        self.sent = []

    def send_welcome(self, user: User) -> None:
        message = f"Welcome, {user.display_name}!"
        self.sent.append(message)
        print(f"[notification] {message}")


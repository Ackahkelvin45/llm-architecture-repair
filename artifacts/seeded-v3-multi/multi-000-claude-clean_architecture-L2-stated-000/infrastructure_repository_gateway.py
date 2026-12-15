"""Infrastructure layer: concrete adapters implementing domain ports."""

from typing import Dict, Optional

from domain_entity import User
from domain_interfaces import UserRepository, NotificationGateway


class InMemoryUserRepository(UserRepository):
    """A simple in-memory persistence adapter for users.

    properties: infrastructure_adapter
    """

    def __init__(self):
        self._storage: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        for user in self._storage.values():
            if user.email == email:
                return user
        return None

    def save(self, user: User) -> None:
        self._storage[user.user_id] = user


class EmailNotificationGateway(NotificationGateway):
    """A concrete adapter simulating an external email provider call.

    properties: external
    """

    def send_welcome_message(self, email: str, display_name: str) -> None:
        # In a real system this would call an external email API.
        print(f"[EmailNotificationGateway] Sending welcome email to "
              f"{display_name} <{email}>")
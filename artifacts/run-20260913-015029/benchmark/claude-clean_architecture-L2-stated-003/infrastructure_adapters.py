from typing import Dict, Optional

from domain_entity import User
from domain_interfaces import UserRepository, EmailGateway


class InMemoryUserRepository(UserRepository):
    """In-memory adapter implementing the UserRepository port.

    Suitable for tests and demos; a production system would replace
    this with a database-backed implementation without touching the
    application or domain layers.
    """

    def __init__(self):
        self._users: Dict[str, User] = {}
        self._counter = 0

    def get_by_username(self, username: str) -> Optional[User]:
        return self._users.get(username)

    def save(self, user: User) -> None:
        self._users[user.username] = user

    def next_identity(self) -> int:
        self._counter += 1
        return self._counter


class SmtpEmailGateway(EmailGateway):
    """Concrete adapter that would deliver email via an SMTP service.

    properties: external
    """

    def send_welcome_email(self, user: User) -> None:
        # In a real system this would open a network connection to an
        # external SMTP server. Here we simply simulate the side effect.
        print(f"[SmtpEmailGateway] Welcome email sent to {user.email}")
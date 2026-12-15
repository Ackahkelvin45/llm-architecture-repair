"""Infrastructure layer: concrete adapters implementing domain interfaces."""
from domain_entity import User, UserRepository, EmailGateway


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of the UserRepository interface.

    Suitable for tests and demos; a real deployment could swap this
    for a SQL- or NoSQL-backed implementation without touching the
    application or domain layers.
    """

    def __init__(self):
        self._store = {}

    def save(self, user: User) -> None:
        self._store[user.username] = user

    def find_by_username(self, username: str):
        return self._store.get(username)


class ConsoleEmailGateway(EmailGateway):
    """Infrastructure adapter that simulates sending email via stdout."""

    def send_welcome_email(self, user: User) -> None:
        print(f"[email] Welcome email sent to {user.email}")
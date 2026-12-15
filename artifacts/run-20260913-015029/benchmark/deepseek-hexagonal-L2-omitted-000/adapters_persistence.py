"""Adapters implementing outbound ports with in-memory storage."""
import uuid

from core_domain import User
from ports_interfaces import IdGeneratorPort, NotificationPort, UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A dictionary-backed user repository used for local runs and tests."""

    def __init__(self) -> None:
        self._by_id: dict[str, User] = {}
        self._by_email: dict[str, str] = {}

    def save(self, user: User) -> None:
        """Store the user keyed by id and index the email."""
        self._by_id[user.user_id] = user
        self._by_email[user.email] = user.user_id

    def find_by_email(self, email: str) -> User | None:
        """Look up a user by their email address."""
        user_id = self._by_email.get(email)
        return self._by_id.get(user_id) if user_id else None

    def find_by_id(self, user_id: str) -> User | None:
        """Look up a user by their identifier."""
        return self._by_id.get(user_id)


class UuidIdGenerator(IdGeneratorPort):
    """Generates identifiers using UUID4."""

    def new_id(self) -> str:
        """Return a fresh UUID4 hex string."""
        return uuid.uuid4().hex


class ConsoleWelcomeNotifier(NotificationPort):
    """Prints a welcome message to stdout instead of sending email."""

    def send_welcome(self, user: User) -> None:
        """Print a welcome line for the given user."""
        print(f"[welcome] hello {user.display_name} <{user.email}>")
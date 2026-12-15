"""Driven adapters backed by in-memory data structures.

These adapters implement the outbound ports declared in ports_user.py and
have no knowledge of the domain core beyond the data they persist.
"""

from ports_user import NotificationSender, PasswordHasher, UserRepository


class InMemoryUserRepository(UserRepository):
    """A UserRepository adapter that keeps users in a dictionary."""

    def __init__(self) -> None:
        self._users = {}
        self._counter = 0

    def save(self, user) -> None:
        """Store the user keyed by its id."""
        self._users[user.user_id] = user

    def find_by_email(self, email: str):
        """Scan stored users for a matching email."""
        for user in self._users.values():
            if user.email == email:
                return user
        return None

    def next_id(self) -> str:
        """Generate sequential user ids."""
        self._counter += 1
        return f"u{self._counter}"

    def all_users(self) -> list:
        """Return every stored user (adapter specific helper)."""
        return list(self._users.values())


class SimplePasswordHasher(PasswordHasher):
    """A PasswordHasher adapter using a simple deterministic scheme."""

    _PREFIX = "hashed::"

    def hash(self, raw_password: str) -> str:
        """Return the prefixed form of the raw password."""
        return self._PREFIX + raw_password

    def verify(self, raw_password: str, password_hash: str) -> bool:
        """Compare the hashed raw password against the stored hash."""
        return self.hash(raw_password) == password_hash


class LoggingNotificationSender(NotificationSender):
    """A NotificationSender adapter that records messages in a list."""

    def __init__(self) -> None:
        self.sent = []

    def send_welcome(self, email: str) -> None:
        """Record a welcome message for the given address."""
        message = f"Welcome, {email}!"
        self.sent.append(message)
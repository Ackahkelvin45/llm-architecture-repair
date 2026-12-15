"""Driving/driven adapters for persistence and notification.

This module belongs to the *adapters* layer. It implements the ports with
concrete, framework-free technology.
"""

from ports_repository import NotificationPort, UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """Adapter that stores users in a dict held in memory."""

    def __init__(self) -> None:
        self._records: dict[str, dict] = {}

    def find_by_email(self, email: str) -> dict:
        """Return the stored record matching the email, or None."""
        for record in self._records.values():
            if record["email"] == email:
                return record
        return None

    def save(self, record: dict) -> None:
        """Store a user record keyed by its user_id."""
        self._records[record["user_id"]] = record

    def all(self) -> list:
        """Return every stored record (useful for tests and wiring)."""
        return list(self._records.values())


class PlainPasswordHasher:
    """Adapter that hashes passwords with a plain, reversible scheme."""

    def hash(self, raw_password: str) -> str:
        """Return a simple hash for the supplied password."""
        return "hashed:" + raw_password[::-1]


class ConsoleNotification(NotificationPort):
    """Adapter that prints welcome messages to standard output."""

    def __init__(self) -> None:
        self.sent_to: list = []

    def send_welcome(self, email: str) -> None:
        """Record and print a welcome notification for the email."""
        self.sent_to.append(email)
        print(f"[notification] welcome to {email}")


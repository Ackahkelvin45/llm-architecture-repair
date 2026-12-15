"""Notification adapter module.

Provides concrete implementations of the NotificationPort and the
PasswordHasherPort. These adapters handle technology-specific concerns
(here, simple console output and a naive hash) that the core does not
need to know about.
"""

import hashlib
from core_domain import User
from ports_interfaces import NotificationPort, PasswordHasherPort


class ConsoleNotifier(NotificationPort):
    """Sends welcome notifications by printing them to the console."""

    def send_welcome_message(self, user: User) -> None:
        print(f"[notification] Welcome, {user.username}! A confirmation was sent to {user.email}.")


class SimpleSha256Hasher(PasswordHasherPort):
    """Hashes passwords using SHA-256 (for demonstration purposes only)."""

    def hash_password(self, plain_password: str) -> str:
        return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()
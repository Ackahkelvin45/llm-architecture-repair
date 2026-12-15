"""Domain model for user accounts.

This module is part of the Model layer. It must not import the controller
layer or the view layer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class UserRecord:
    """A persisted user record.

    properties: authenticated
    """

    username: str
    password_hash: str
    authenticated: bool = False


class UserRepository:
    """In-memory data access object for users."""

    def __init__(self) -> None:
        self._users: Dict[str, UserRecord] = {}

    def add(self, username: str, password_hash: str) -> UserRecord:
        """Persist a new user record and return it."""
        record = UserRecord(username=username, password_hash=password_hash)
        self._users[username] = record
        return record

    def find(self, username: str) -> Optional[UserRecord]:
        """Return the user record for *username* or None."""
        return self._users.get(username)

    def all(self) -> list[UserRecord]:
        """Return every stored user record."""
        return list(self._users.values())
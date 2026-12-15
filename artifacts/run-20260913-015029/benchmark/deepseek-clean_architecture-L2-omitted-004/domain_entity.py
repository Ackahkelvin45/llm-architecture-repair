"""Domain layer: pure business entities and repository interfaces."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


class DomainError(Exception):
    """Base error type for domain rule violations."""


@dataclass
class User:
    """A registered user of the system, identified by email."""

    user_id: int
    email: str
    name: str
    is_active: bool = True

    def deactivate(self) -> None:
        """Mark this user as inactive, preventing future logins."""
        if not self.is_active:
            raise DomainError(f"User {self.email} is already inactive")
        self.is_active = False


class UserRepository:
    """Abstract persistence port for User aggregates.

    Concrete implementations live in the infrastructure layer; the domain
    only depends on this interface.
    """

    def add(self, user: User) -> User:
        """Persist a new user and return it with an assigned identifier."""
        raise NotImplementedError

    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, or None if absent."""
        raise NotImplementedError

    def list_all(self) -> List[User]:
        """Return every stored user."""
        raise NotImplementedError
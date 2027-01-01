"""Application layer: ports (abstract interfaces) used by use cases.

These abstract classes decouple the application's business logic from
any concrete technology. Infrastructure modules provide the real
implementations; the presentation layer never talks to them directly.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entities import User, Email


class UserRepository(ABC):
    """Port describing persistence operations required for users."""

    @abstractmethod
    def exists_by_email(self, email: Email) -> bool:
        """Return True if a user with the given email already exists."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: Email) -> Optional[User]:
        """Return the user matching the email, or None."""
        raise NotImplementedError


class PasswordHasher(ABC):
    """Port describing how passwords are hashed and verified."""

    @abstractmethod
    def hash(self, plain_text: str) -> str:
        """Return a hashed representation of the given plain text."""
        raise NotImplementedError

    @abstractmethod
    def verify(self, plain_text: str, hashed: str) -> bool:
        """Return True if plain_text matches the given hash."""
        raise NotImplementedError


class IdGenerator(ABC):
    """Port describing generation of unique identifiers."""

    @abstractmethod
    def new_id(self) -> str:
        """Return a new unique identifier string."""
        raise NotImplementedError
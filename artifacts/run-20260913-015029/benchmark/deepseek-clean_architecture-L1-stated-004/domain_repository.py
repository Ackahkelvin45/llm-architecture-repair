"""Domain layer: repository abstraction used by the application layer.

Defining the port here lets the application depend on an interface while
the concrete implementation lives elsewhere.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence port for User entities."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, or None."""
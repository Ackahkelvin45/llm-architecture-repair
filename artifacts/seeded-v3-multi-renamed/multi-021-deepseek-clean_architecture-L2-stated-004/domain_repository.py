"""Repository interface (port) defined in the domain layer.

The domain and application layers depend only on this abstract contract,
never on a concrete persistence implementation.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence port for User entities.

    properties: transactional
    """

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a user."""

    @abstractmethod
    def find_by_email(self, email: str) -> User | None:
        """Look up a user by email address."""
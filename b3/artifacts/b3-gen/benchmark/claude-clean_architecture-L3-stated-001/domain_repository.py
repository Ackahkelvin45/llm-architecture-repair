from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence port for User entities, defined inward so that
    outer layers (application) depend on this interface rather than on any
    concrete storage technology.

    properties: none
    """

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str):
        """Return the user with the given username, or None if absent."""
        raise NotImplementedError
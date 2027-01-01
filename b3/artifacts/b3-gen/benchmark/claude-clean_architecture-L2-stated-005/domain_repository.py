"""Domain-level persistence port for the User aggregate."""

from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """
    Port describing the persistence operations required by the domain
    for managing User aggregates. Concrete storage technology is an
    infrastructure concern and must be supplied by an adapter.
    """

    @abstractmethod
    def find_by_username(self, username):
        """Return the User with the given username, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def add(self, user: User):
        """Persist a new User aggregate."""
        raise NotImplementedError
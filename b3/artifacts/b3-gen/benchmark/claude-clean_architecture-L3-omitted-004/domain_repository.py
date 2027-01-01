"""Domain layer: repository port (interface) for persisting User entities."""

from domain_entity import User


class UserRepository:
    """Abstract repository contract for User persistence.

    Concrete infrastructure adapters must implement these methods.
    """

    def add(self, user: User) -> None:
        """Persist a new user. Must be implemented by subclasses."""
        raise NotImplementedError

    def get_by_username(self, username: str):
        """Retrieve a user by username, or None if not found."""
        raise NotImplementedError

    def exists(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        raise NotImplementedError

    def next_identity(self) -> int:
        """Produce the next available unique identifier for a new user."""
        raise NotImplementedError
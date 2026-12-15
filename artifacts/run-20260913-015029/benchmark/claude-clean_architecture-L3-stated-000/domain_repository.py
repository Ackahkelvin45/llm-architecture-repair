"""Domain-level repository interface (port) for User persistence."""

from domain_entity import User


class UserRepository:
    """Abstract repository port for storing and retrieving User entities.

    This interface belongs to the domain layer and defines the contract
    that outer layers (infrastructure) must fulfil. The domain layer
    depends only on this abstraction, never on a concrete implementation.
    """

    def save(self, user: User) -> None:
        raise NotImplementedError

    def find_by_email(self, email: str):
        raise NotImplementedError
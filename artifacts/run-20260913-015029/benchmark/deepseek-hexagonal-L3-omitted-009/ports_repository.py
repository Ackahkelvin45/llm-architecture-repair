"""Repository port declared by the core.

Any concrete persistence adapter must implement this interface so the
core can store and retrieve orders without knowing the storage details.
"""

from abc import ABC, abstractmethod

from core_entity import Order


class OrderRepositoryPort(ABC):
    """Abstract port describing how orders are persisted."""

    @abstractmethod
    def save(self, order: Order) -> Order:
        """Persist the given order and return the stored representation."""
        raise NotImplementedError

    @abstractmethod
    def get(self, reference: str) -> Order:
        """Return the order stored under the given reference.

        Raises KeyError if no such order exists.
        """
        raise NotImplementedError

    @abstractmethod
    def all(self) -> list:
        """Return every order currently held by the store."""
        raise NotImplementedError
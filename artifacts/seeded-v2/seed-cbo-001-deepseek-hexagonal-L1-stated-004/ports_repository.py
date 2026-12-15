"""Port definitions for persistence and notification.

These are pure interface declarations (abstract base classes). They define what
the application core needs from the outside world, without knowing anything
about how it is provided. Ports must not import core or adapters.
"""

from abc import ABC, abstractmethod
from typing import List


class OrderRepositoryPort(ABC):
    """Secondary port describing how orders are persisted."""

    @abstractmethod
    def next_id(self) -> int:
        """Return the next available order identifier."""
        raise NotImplementedError

    @abstractmethod
    def save(self, order) -> None:
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: int):
        """Retrieve an order by its identifier, or None if missing."""
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List:
        """Return every stored order."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Secondary port describing how customers are notified."""

    @abstractmethod
    def notify_customer(self, customer: str, message: str) -> None:
        """Deliver a message to a customer."""
        raise NotImplementedError
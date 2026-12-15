"""Ports (interfaces) that the application core requires from the outside world."""

from abc import ABC, abstractmethod
from typing import List, Optional


class OrderRepositoryPort(ABC):
    """Abstract port describing persistence operations for orders."""

    @abstractmethod
    def save(self, order) -> None:
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, order_id: str) -> Optional[object]:
        """Return the order with the given id, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List[object]:
        """Return every stored order."""
        raise NotImplementedError


class PaymentGatewayPort(ABC):
    """Abstract port describing the external payment provider."""

    @abstractmethod
    def charge(self, customer_id: str, amount_cents: int) -> bool:
        """Charge the customer; return True on success."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Abstract port describing customer notifications."""

    @abstractmethod
    def notify(self, customer_id: str, message: str) -> None:
        """Send a message to the customer."""
        raise NotImplementedError
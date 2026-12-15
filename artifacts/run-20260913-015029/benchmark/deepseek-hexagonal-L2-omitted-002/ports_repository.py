"""Ports (interfaces) that the core requires from the outside world.

These are abstract contracts. Adapters implement them. The core depends
only on these abstractions, never on concrete infrastructure.
"""
from abc import ABC, abstractmethod
from typing import Optional, List


class OrderRepositoryPort(ABC):
    """Persistence port describing how orders are stored and retrieved."""

    @abstractmethod
    def save(self, order) -> None:
        """Persist the given order (create or update)."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: str):
        """Return the order with the given id, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List:
        """Return all stored orders."""
        raise NotImplementedError


class PaymentGatewayPort(ABC):
    """Outbound port for charging a customer for a placed order."""

    @abstractmethod
    def charge(self, customer_id: str, amount_cents: int) -> str:
        """Charge the customer and return a payment confirmation id."""
        raise NotImplementedError
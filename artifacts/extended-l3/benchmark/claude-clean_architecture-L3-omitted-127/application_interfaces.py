"""Ports required by the application layer but implemented by infrastructure."""

from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Port describing an external payment processing capability."""

    @abstractmethod
    def charge(self, customer_id: str, amount: float, currency: str) -> bool:
        """Attempt to charge the given amount and return whether it succeeded."""


class OrderIdGenerator(ABC):
    """Port describing generation of unique order identifiers."""

    @abstractmethod
    def next_id(self) -> str:
        """Return a new unique order id."""
"""Port definitions (abstract boundaries) for the order-placement feature.

Ports must not import core or adapters. They only declare the contracts
that adapters implement and that core depends on through abstraction.
"""

from abc import ABC, abstractmethod


class OrderRepositoryPort(ABC):
    """Abstract boundary for persisting and retrieving orders."""

    @abstractmethod
    def save(self, order) -> None:
        """Persist an order, creating or updating it."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str):
        """Retrieve an order by its identifier, or None if absent."""
        raise NotImplementedError


class PaymentGatewayPort(ABC):
    """Abstract boundary for charging a customer's payment method."""

    @abstractmethod
    def charge(self, amount: float, card_token: str) -> bool:
        """Attempt to charge `amount` using `card_token`.

        Returns True on success, False on decline.
        """
        raise NotImplementedError


class StockCheckerPort(ABC):
    """Abstract boundary for verifying product stock availability."""

    @abstractmethod
    def has_stock(self, product_id: str, quantity: int) -> bool:
        """Return True if enough stock exists for the given quantity."""
        raise NotImplementedError
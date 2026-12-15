"""Application layer: ports (interfaces) the application depends on.

The application layer owns these abstractions so that inner code never
depends on outward-facing infrastructure.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order


class OrderRepository(ABC):
    """Port describing how orders are persisted."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist an order aggregate."""

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Fetch an order by its identifier, or None."""

    @abstractmethod
    def next_identity(self) -> str:
        """Allocate a new order identifier."""


class PaymentGateway(ABC):
    """Port describing an external payment provider."""

    @abstractmethod
    def charge(self, order_id: str, amount: float, currency: str) -> str:
        """Charge the customer and return a payment reference."""
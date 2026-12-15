"""Ports module: abstract interfaces that the core exposes and consumes.

Ports are pure contracts. They must not import core or adapters, so all
crossing data is expressed via primitives or plain containers that the
adapter layer can satisfy without leaking infrastructure details.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List


class OrderRepositoryPort(ABC):
    """Driven port describing persistence operations the core requires."""

    @abstractmethod
    def save(self, order_snapshot: Dict[str, Any]) -> None:
        """Persist the serialized state of an order."""

    @abstractmethod
    def find_by_id(self, order_id: str) -> Dict[str, Any] | None:
        """Return the serialized state of an order, or None if absent."""


class PaymentPort(ABC):
    """Driven port describing the payment gateway the core depends on."""

    @abstractmethod
    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Charge a customer and return a payment reference."""


class NotificationPort(ABC):
    """Driven port for notifying customers about order events."""

    @abstractmethod
    def notify(self, customer_id: str, message: str) -> None:
        """Deliver a notification message to a customer."""


class OrderServicePort(ABC):
    """Driving port exposing order operations to inbound adapters."""

    @abstractmethod
    def place_order(
        self,
        customer_id: str,
        lines: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Place an order from primitive input and return its snapshot."""
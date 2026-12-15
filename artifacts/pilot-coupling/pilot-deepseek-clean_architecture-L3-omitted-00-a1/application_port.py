"""Application layer: driven port interfaces (protocol definitions).

Ports express what the application needs from the outside world without
committing to an implementation. They are defined with duck-typing-friendly
abstract base classes so adapters in the infrastructure ring can implement
them.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class CustomerRepositoryPort(ABC):
    """Port for reading customer records."""

    @abstractmethod
    def find_by_id(self, customer_id: str) -> Optional[Any]:
        """Return the customer with the given id, or ``None`` if absent."""


class OrderRepositoryPort(ABC):
    """Port for persisting order aggregates."""

    @abstractmethod
    def save(self, order: Any) -> None:
        """Persist the given order aggregate (insert or update)."""

    @abstractmethod
    def find_by_id(self, order_id: str) -> Optional[Any]:
        """Return the order with the given id, or ``None`` if absent."""


class EventPublisherPort(ABC):
    """Port for broadcasting domain events to interested subscribers."""

    @abstractmethod
    def publish_all(self, events: List[Dict[str, Any]]) -> None:
        """Publish each event mapping in the supplied list."""
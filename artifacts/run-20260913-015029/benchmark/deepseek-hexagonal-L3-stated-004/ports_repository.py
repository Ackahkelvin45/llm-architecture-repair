"""Ports describing persistence and notification needs of the core.

Ports are abstract contracts. They must not import core or adapters.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List


class ports_ProductRepository(ABC):
    """Abstract store for product records."""

    @abstractmethod
    def load_all(self) -> List[Dict]:
        """Return every stored product as a plain mapping."""

    @abstractmethod
    def save(self, sku: str, data: Dict) -> None:
        """Persist a single product mapping."""


class ports_ReservationRepository(ABC):
    """Abstract store for reservation records."""

    @abstractmethod
    def save(self, reservation_id: str, data: Dict) -> None:
        """Persist a single reservation mapping."""

    @abstractmethod
    def delete(self, reservation_id: str) -> None:
        """Remove a reservation mapping."""


class ports_Notifier(ABC):
    """Abstract outgoing notification channel."""

    @abstractmethod
    def notify(self, customer: str, message: str) -> None:
        """Deliver a message to a customer."""
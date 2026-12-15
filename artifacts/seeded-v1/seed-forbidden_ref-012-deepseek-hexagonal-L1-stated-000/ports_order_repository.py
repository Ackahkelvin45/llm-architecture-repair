"""Ports (abstract interfaces) for order persistence.

Part of the 'ports' role. This module must not import core or adapters.
Defining ports here means the application layer and adapters can depend on
these abstractions without depending on one another.
"""

from abc import ABC, abstractmethod
import core_order


class OrderRepositoryPort(ABC):
    """Outbound port describing how orders are stored and retrieved."""

    @abstractmethod
    def save(self, order_id: str, payload: dict) -> None:
        """Persist an order payload keyed by its identifier."""

    @abstractmethod
    def get(self, order_id: str) -> "dict | None":
        """Return a stored order payload, or None when absent."""

    @abstractmethod
    def list_ids(self) -> list:
        """Return every stored order identifier."""
    def _seed_use_ordererror(self, dep: core_order.OrderError):
        return dep

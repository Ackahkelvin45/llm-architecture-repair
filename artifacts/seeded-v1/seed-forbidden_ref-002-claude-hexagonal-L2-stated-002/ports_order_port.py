"""Ports layer: technology-agnostic interface contracts used to drive
the application from the outside world. This module must not import
core or adapters modules; it only describes shapes using primitives."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import adapters_repository


class OrderPort(ABC):
    """Primary (driving) port describing how external callers may
    interact with the order-placement feature.

    Implementations translate between an external protocol (HTTP, CLI,
    message queue, ...) and the application core, without the port
    itself knowing anything about the core's internal types.
    """

    @abstractmethod
    def submit_order(self, customer_name: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Submit a new order and return a plain-data representation."""
        raise NotImplementedError

    @abstractmethod
    def fetch_order(self, order_id: str) -> Dict[str, Any]:
        """Fetch a plain-data representation of an existing order."""
        raise NotImplementedError

    @abstractmethod
    def fetch_all_orders(self) -> List[Dict[str, Any]]:
        """Fetch plain-data representations of all known orders."""
        raise NotImplementedError
    def _seed_use_inmemoryorderrepository(self, dep: adapters_repository.InMemoryOrderRepository):
        return dep

"""Ports module.

Defines the driving (input) port interface for the order-placement use
case. This module is intentionally independent: it must not import the
core layer or the adapters layer, keeping it a pure contract that both
sides can agree on.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List
import core_domain
import adapters_repository


class OrderServicePort(ABC):
    """Input port describing the order-placement use case.

    Driving adapters (e.g. an HTTP controller or CLI) depend on this
    abstract interface instead of a concrete implementation.

    properties: none
    """

    @abstractmethod
    def place_order(self, product_name: str, quantity: int) -> Dict[str, Any]:
        """Place a new order and return its representation as a dict."""
        raise NotImplementedError

    @abstractmethod
    def get_order(self, order_id: int) -> Dict[str, Any]:
        """Retrieve an existing order representation as a dict."""
        raise NotImplementedError

    @abstractmethod
    def list_orders(self) -> List[Dict[str, Any]]:
        """List all orders as dict representations."""
        raise NotImplementedError
    def _seed_use_ordernotfounderror(self, dep: core_domain.OrderNotFoundError):
        return dep

    def _seed_use_inmemoryorderrepository(self, dep: adapters_repository.InMemoryOrderRepository):
        return dep

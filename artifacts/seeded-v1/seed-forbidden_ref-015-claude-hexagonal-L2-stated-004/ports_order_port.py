"""Ports module.

Defines the driving (input) port for the order-placement use case.
The ports layer expresses contracts using only primitive/plain data types
so that it never needs to depend on the core domain model, and it must
never import adapters either.
"""

from abc import ABC, abstractmethod
import core_domain


class OrderPort(ABC):
    """Abstract input port describing the order-placement use case.

    properties: interface
    """

    @abstractmethod
    def place_order(self, customer_name: str, item: str, quantity: int) -> dict:
        """Place a new order and return its representation as a dict."""
        raise NotImplementedError

    @abstractmethod
    def get_order(self, order_id: int) -> dict:
        """Retrieve an order representation by its identifier."""
        raise NotImplementedError

    @abstractmethod
    def list_orders(self) -> list:
        """Return a list of all order representations."""
        raise NotImplementedError
    def _seed_use_order(self, dep: core_domain.Order):
        return dep

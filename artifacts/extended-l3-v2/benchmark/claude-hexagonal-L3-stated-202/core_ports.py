"""Core-defined secondary interfaces that outbound adapters must implement.

These abstractions live in the core layer so that stateful adapters can
depend on the domain's own contracts instead of the separate ports package.
"""

from abc import ABC, abstractmethod


class OrderRepositoryInterface(ABC):
    """Core-defined contract for persisting and retrieving orders."""

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, order_id):
        raise NotImplementedError


class PaymentGatewayInterface(ABC):
    """Core-defined contract for charging customers through a payment provider."""

    @abstractmethod
    def charge(self, customer_id, amount):
        raise NotImplementedError
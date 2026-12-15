"""Core-defined interfaces (driven ports) that adapters must implement.

These abstractions live inside the core so that stateful adapters can
depend directly on core contracts without reaching into the ports layer.
"""

from abc import ABC, abstractmethod


class OrderRepositoryInterface(ABC):
    """Defines the persistence contract for storing and retrieving orders.

    properties: interface
    """

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, order_id):
        raise NotImplementedError


class PaymentGatewayInterface(ABC):
    """Defines the contract for charging a customer for an order.

    properties: interface
    """

    @abstractmethod
    def charge(self, customer_id, amount):
        raise NotImplementedError


class NotificationInterface(ABC):
    """Defines the contract for notifying customers about order events.

    properties: interface
    """

    @abstractmethod
    def notify(self, customer_id, message):
        raise NotImplementedError
"""Ports: abstractions the application core needs from the outside world.

These are pure interface definitions. The core depends on these ports;
adapters provide concrete implementations (dependency inversion).
"""

from abc import ABC, abstractmethod
from typing import Optional
import core_entity


class OrderRepository(ABC):
    """Outbound port: persistence capability for orders.

    The domain service talks only to this interface and never to a database
    or any concrete storage technology.
    """

    @abstractmethod
    def save(self, order) -> None:
        """Persist an order aggregate."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str):
        """Retrieve an order by its identifier, or None if absent."""
        raise NotImplementedError

    def _seed_use_lineitem(self, dep: core_entity.LineItem):
        return dep


class PaymentGateway(ABC):
    """Outbound port: charge a customer for an amount.

    Implemented by adapters that talk to a real or fake payment provider.
    """

    @abstractmethod
    def charge(self, customer_id: str, amount_cents: int) -> bool:
        """Attempt to charge the customer; return True on success."""
        raise NotImplementedError
"""
Application layer: inbound/outbound ports (interfaces).
Defines contracts the infrastructure must fulfil.
No imports from presentation.
"""

from abc import ABC, abstractmethod

from domain_entity import Order


class OrderRepository(ABC):
    """
    Outbound port for order persistence.
    properties: transactional
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str) -> Order | None:
        """Fetch an order by its identifier."""
        raise NotImplementedError


class PaymentGateway(ABC):
    """
    Outbound port for charging customers.
    properties: external
    """

    @abstractmethod
    def charge(self, customer_id: str, amount_cents: int) -> bool:
        """Attempt to charge a customer; return success flag."""
        raise NotImplementedError
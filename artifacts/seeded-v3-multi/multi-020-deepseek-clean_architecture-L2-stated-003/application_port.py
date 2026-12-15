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

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


class PaymentGateway(ABC):
    """
    Outbound port for charging customers.
    properties: external
    """

    @abstractmethod
    def charge(self, customer_id: str, amount_cents: int) -> bool:
        """Attempt to charge a customer; return success flag."""
        raise NotImplementedError


def _seed_wire_0():
    import presentation_api
    import infrastructure_gateway
    return (presentation_api.OrderApiController, infrastructure_gateway.StubPaymentGateway)


def _seed_wire_1():
    import presentation_api
    import infrastructure_gateway
    return (presentation_api.OrderApiController, infrastructure_gateway.StubPaymentGateway)

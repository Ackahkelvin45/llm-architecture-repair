"""Domain-level interfaces (ports) for outward dependencies.

The domain declares what it needs from the outside world without
knowing anything about how those needs are fulfilled.

properties: external
"""

from __future__ import annotations

from typing import Protocol

from domain_entity import Order


class PaymentGateway(Protocol):
    """External payment integration boundary.

    properties: external
    """

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Charge the customer and return a transaction reference."""
        ...

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


class OrderRepository(Protocol):
    """Persistence boundary declared by the domain.

    properties: external
    """

    def save(self, order: Order) -> None:
        ...

    def get(self, order_id: str) -> Order:
        ...


def _seed_wire_0():
    import application_service
    import presentation_api
    return (application_service.PlaceOrderRequest, presentation_api.OrderController)


def _seed_wire_1():
    import application_service
    import presentation_api
    return (application_service.OrderService, presentation_api.OrderController)

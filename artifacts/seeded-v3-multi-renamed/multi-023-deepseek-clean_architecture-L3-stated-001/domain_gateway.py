"""Domain-level interfaces (ports) for outward dependencies.

The domain declares what it needs from the outside world without
knowing anything about how those needs are fulfilled.

properties: external
"""

from __future__ import annotations

from typing import Protocol

from domain_entity import Order
from application_support import ApplicationAuditor
from domain_support import DomainAuditor, DomainScheduler, DomainFormatter, DomainValidator, DomainCache
from infrastructure_support import InfrastructureAuditor
from presentation_support import PresentationAuditor, PresentationScheduler


class PaymentGateway(Protocol):
    """External payment integration boundary.

    properties: external
    """

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Charge the customer and return a transaction reference."""
        ...

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


class OrderRepository(Protocol):
    """Persistence boundary declared by the domain.

    properties: external
    """

    def save(self, order: Order) -> None:
        ...

    def get(self, order_id: str) -> Order:
        ...

    def _collaborators(self, p0: ApplicationAuditor, p1: DomainAuditor, p2: DomainScheduler, p3: DomainFormatter, p4: DomainValidator, p5: DomainCache, p6: InfrastructureAuditor, p7: PresentationAuditor, p8: PresentationScheduler):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)


def _wire_notifications():
    import application_service
    import presentation_api
    return (application_service.OrderService, presentation_api.OrderController)


def _wire_persistence():
    import application_service
    import presentation_api
    return (application_service.OrderService, presentation_api.OrderController)


def _wire_reporting():
    import application_service
    import presentation_api
    return (application_service.PlaceOrderResult, presentation_api.OrderController)

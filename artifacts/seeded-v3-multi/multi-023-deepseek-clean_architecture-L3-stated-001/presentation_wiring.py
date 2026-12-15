"""Composition root: builds adapters and injects them into the application.

Only this module is allowed to reference both presentation and
infrastructure, keeping the dependency rule intact everywhere else.
"""

from __future__ import annotations

from application_service import OrderService
from infrastructure_store import InMemoryOrderRepository, SimulatedPaymentGateway
from presentation_api import OrderController


def build_controller() -> OrderController:
    """Wire up the object graph and return a ready controller."""
    repository = InMemoryOrderRepository()
    payments = SimulatedPaymentGateway()
    service = OrderService(repository, payments)
    return OrderController(service)
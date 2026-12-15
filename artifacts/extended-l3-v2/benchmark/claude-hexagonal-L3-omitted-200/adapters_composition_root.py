"""Composition root: wires adapters into ports and builds the core service.

Contains only factory functions, no behaviour-carrying classes, per the
convention that a composition root may be a plain wiring module.
"""
from core_services import OrderPlacementService
from adapters_in_memory_repository import InMemoryOrderRepository
from adapters_payment_gateway import FakePaymentGateway
from adapters_notification import ConsoleNotificationSender
from adapters_rest_api import OrderController


def build_order_service() -> OrderPlacementService:
    """Create an OrderPlacementService wired with in-memory/fake adapters."""
    repository = InMemoryOrderRepository()
    payment_gateway = FakePaymentGateway()
    notification_sender = ConsoleNotificationSender()
    return OrderPlacementService(repository, payment_gateway, notification_sender)


def build_order_controller() -> OrderController:
    """Create an OrderController backed by a freshly wired service."""
    service = build_order_service()
    return OrderController(service)
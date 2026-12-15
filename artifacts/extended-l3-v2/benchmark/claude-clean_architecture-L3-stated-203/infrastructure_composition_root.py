"""Composition root wiring together concrete implementations across all layers.

This module intentionally holds only factory functions (no classes), acting
as the single place where presentation, application, domain and
infrastructure modules are assembled together.
"""

from infrastructure_persistence import InMemoryOrderRepository
from infrastructure_payment_gateway import SimplePaymentGateway
from application_service import OrderService
from presentation_api import OrderController


def create_order_repository():
    """Factory returning a fresh in-memory order repository instance."""
    return InMemoryOrderRepository()


def create_payment_gateway():
    """Factory returning the payment gateway adapter instance."""
    return SimplePaymentGateway()


def create_order_service():
    """Factory wiring the application service with its infrastructure dependencies."""
    repository = create_order_repository()
    gateway = create_payment_gateway()
    return OrderService(repository, gateway)


def create_order_controller():
    """Factory wiring the presentation controller with the application service."""
    return OrderController(create_order_service())
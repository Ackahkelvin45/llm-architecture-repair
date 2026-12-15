"""Composition root for the order-placement feature.

This module contains only factory functions; it wires the controller,
service, repository, and view together so application code has a single
entry point.
"""

from controller_order import OrderController
from controller_order_service import OrderService
from model_order_repository import InMemoryOrderRepository
from view_order import OrderView


def build_order_repository() -> InMemoryOrderRepository:
    """Return a fresh in-memory order repository."""
    return InMemoryOrderRepository()


def build_order_service(repository: InMemoryOrderRepository) -> OrderService:
    """Return an OrderService wired to the given repository."""
    return OrderService(repository)


def build_order_controller(service: OrderService) -> OrderController:
    """Return an OrderController wired to the given service."""
    return OrderController(service)


def build_order_view() -> OrderView:
    """Return a fresh OrderView."""
    return OrderView()


def build_feature() -> tuple[OrderController, OrderView]:
    """Assemble the complete feature and return controller and view."""
    repository = build_order_repository()
    service = build_order_service(repository)
    controller = build_order_controller(service)
    view = build_order_view()
    return controller, view
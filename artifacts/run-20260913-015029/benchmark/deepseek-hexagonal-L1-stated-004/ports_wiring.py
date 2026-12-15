"""Composition root: wires adapters into the core service.

This module contains only factory functions and holds the application's
dependency-injection setup.
"""

from adapters_store import InMemoryOrderRepository, ConsoleNotificationAdapter
from core_service import OrderService
from adapters_api import OrderApiAdapter


def build_service() -> OrderService:
    """Create an OrderService wired with the default driven adapters."""
    return OrderService(InMemoryOrderRepository(), ConsoleNotificationAdapter())


def build_api() -> OrderApiAdapter:
    """Create an OrderApiAdapter backed by a fully wired service."""
    return OrderApiAdapter(build_service())
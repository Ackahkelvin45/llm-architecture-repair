"""Composition root: assembles the object graph for the order feature."""
from __future__ import annotations

from application_service import OrderService
from domain_policy import OrderPolicy
from infrastructure_events import EventPublisher
from infrastructure_logging import EventLog
from infrastructure_store import OrderRepository
from presentation_api import OrderApiController
from presentation_router import Router


def build_event_system() -> tuple[EventPublisher, EventLog]:
    """Create the publisher and subscribe a log collector to order events."""
    publisher = EventPublisher()
    log = EventLog()
    publisher.subscribe("order.placed", log.record)
    return publisher, log


def build_controller() -> tuple[OrderApiController, EventLog]:
    """Wire every layer together and return the API controller plus the log."""
    publisher, log = build_event_system()
    repository = OrderRepository()
    policy = OrderPolicy()
    service = OrderService(repository=repository, events=publisher, policy=policy)
    controller = OrderApiController(service)
    return controller, log


def build_router() -> tuple[Router, EventLog]:
    """Compose the controller and wrap it in a router for dispatch."""
    controller, log = build_controller()
    return Router(controller), log
"""
Domain layer: outbound port interfaces.

These are the persistence and messaging abstractions consumed by the
application layer. They live inward so the application never needs to
reference infrastructure directly.

Must not import application, presentation, or infrastructure.
"""

from abc import ABC, abstractmethod
from typing import List

from domain_entity import Order


class OrderRepository(ABC):
    """Outbound port for persisting orders."""

    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def find(self, order_id: str) -> Order:
        raise NotImplementedError


class EventPublisher(ABC):
    """Outbound port for publishing domain events.

    properties: external
    """

    @abstractmethod
    def publish(self, event_name: str, payload: dict) -> None:
        raise NotImplementedError
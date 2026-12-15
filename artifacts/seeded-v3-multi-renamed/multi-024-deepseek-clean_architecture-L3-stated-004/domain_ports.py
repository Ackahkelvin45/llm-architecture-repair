"""Domain-level ports (interfaces) used by the application layer.

Defining persistence and gateway contracts here keeps the application layer
free of any import on infrastructure. These are plain abstract classes.

properties: external
"""
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order


class OrderRepository(ABC):
    """Abstract persistence port for orders.

    properties: transactional
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        ...

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        ...

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


class PricingGateway(ABC):
    """Abstract port for fetching the current unit price of an SKU.

    properties: external
    """

    @abstractmethod
    def unit_price(self, sku: str) -> float:
        ...


class IdGenerator(ABC):
    """Abstract port for generating order identifiers."""

    @abstractmethod
    def next_id(self) -> str:
        ...


def _wire_notifications():
    import infrastructure_store
    import presentation_api
    return (infrastructure_store.InMemoryOrderRepository, presentation_api.OrderController)


def _wire_persistence():
    import infrastructure_store
    import presentation_api
    return (infrastructure_store.SequentialIdGenerator, presentation_api.OrderController)

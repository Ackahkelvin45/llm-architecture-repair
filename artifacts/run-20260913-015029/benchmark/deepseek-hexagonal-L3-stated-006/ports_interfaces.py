from __future__ import annotations

from typing import Protocol, runtime_checkable

from core_entity import InventoryItem, Order


@runtime_checkable
class OrderRepository(Protocol):
    """Outbound port for persisting orders.

    properties: stateless
    """

    def save(self, order: Order) -> None:
        ...

    def find(self, order_id: str) -> Order | None:
        ...


@runtime_checkable
class InventoryRepository(Protocol):
    """Outbound port for reading and mutating inventory.

    properties: stateless
    """

    def find(self, sku: str) -> InventoryItem | None:
        ...

    def save(self, item: InventoryItem) -> None:
        ...


@runtime_checkable
class NotificationGateway(Protocol):
    """Outbound port for notifying customers.

    properties: stateless
    """

    def send_order_confirmation(self, customer_id: str, order_id: str) -> None:
        ...
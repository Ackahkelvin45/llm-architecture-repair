from __future__ import annotations

from typing import Dict, List

from core_entity import InventoryItem, Order


class InMemoryOrderRepository:
    """Adapter persisting orders in process memory.

    properties: stateful
    """

    def __init__(self) -> None:
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def find(self, order_id: str) -> Order | None:
        return self._store.get(order_id)


class InMemoryInventoryRepository:
    """Adapter managing inventory stock in process memory.

    properties: stateful
    """

    def __init__(self, seed: List[tuple[str, int]] | None = None) -> None:
        self._items: Dict[str, InventoryItem] = {}
        for sku, qty in seed or []:
            self._items[sku] = InventoryItem(sku, qty)

    def find(self, sku: str) -> InventoryItem | None:
        return self._items.get(sku)

    def save(self, item: InventoryItem) -> None:
        self._items[item.sku] = item


class ConsoleNotificationGateway:
    """Adapter writing notifications to standard output.

    properties: stateful
    """

    def __init__(self) -> None:
        self.sent: List[str] = []

    def send_order_confirmation(self, customer_id: str, order_id: str) -> None:
        message = f"Order {order_id} confirmed for customer {customer_id}"
        self.sent.append(message)
        print(message)
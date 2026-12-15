from __future__ import annotations

import uuid
from typing import List, Tuple

from core_entity import Order


class OrderService:
    """Business logic for placing and closing customer orders.

    properties: stateful
    """

    def __init__(self, order_repo, inventory_repo, notifier) -> None:
        self._orders = order_repo
        self._inventory = inventory_repo
        self._notifier = notifier

    def place_order(
        self, customer_id: str, items: List[Tuple[str, int]]
    ) -> Order:
        if not items:
            raise ValueError("Order must contain at least one item")
        order = Order(str(uuid.uuid4()), customer_id)
        for sku, quantity in items:
            item = self._inventory.find(sku)
            if item is None:
                raise LookupError(f"Unknown SKU: {sku}")
            if not item.reserve(quantity):
                raise ValueError(f"Insufficient stock for {sku}")
            order.add_line(sku, quantity, self._price_for(sku))
            self._inventory.save(item)
        order.close()
        self._orders.save(order)
        self._notifier.send_order_confirmation(customer_id, order.order_id)
        return order

    def get_order(self, order_id: str) -> Order | None:
        return self._orders.find(order_id)

    @staticmethod
    def _price_for(sku: str) -> float:
        return 9.99

    def execute(self, customer_id: str, items: List[Tuple[str, int]]) -> Order:
        return self.place_order(customer_id, items)
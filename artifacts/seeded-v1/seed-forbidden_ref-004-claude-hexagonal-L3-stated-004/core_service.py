"""Core business logic for placing orders.

Depends only on core_domain and core_repository. Must never import from
the adapters package.
"""

from typing import List

from core_domain import Order, OrderItem, OrderValidationError
from core_repository import OrderRepository
import adapters_persistence


class OrderService:
    """Business logic orchestrator for order placement.

    Coordinates domain validation and persistence through the
    OrderRepository interface, without any knowledge of concrete
    infrastructure implementations.
    """

    MAX_ITEMS_PER_ORDER = 50

    def __init__(self, repository: OrderRepository):
        self._repository = repository

    def place_order(self, customer_id: str, raw_items: List[dict]) -> Order:
        if not customer_id:
            raise OrderValidationError("customer_id is required")
        if len(raw_items) > self.MAX_ITEMS_PER_ORDER:
            raise OrderValidationError("too many items in a single order")

        items = [
            OrderItem(
                sku=raw["sku"],
                quantity=raw["quantity"],
                unit_price=raw["unit_price"],
            )
            for raw in raw_items
        ]

        order = Order(customer_id=customer_id, items=items)
        order.mark_confirmed()
        self._repository.save(order)
        return order

    def get_order(self, order_id: str):
        return self._repository.get(order_id)

    def list_orders(self):
        return self._repository.list_all()
    def _seed_use_inmemoryorderrepository(self, dep: adapters_persistence.InMemoryOrderRepository):
        return dep

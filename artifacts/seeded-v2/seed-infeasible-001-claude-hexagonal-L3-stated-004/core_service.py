"""Core business logic for placing orders.

Depends only on core_domain and core_repository. Must never import from
the adapters package.
"""

from typing import List

from core_domain import Order, OrderItem, OrderValidationError
from core_repository import OrderRepository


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
    def _seed_local(self):
        return (SeedLocal0(), SeedLocal1(), SeedLocal2(), SeedLocal3(), SeedLocal4(), SeedLocal5(), SeedLocal6(), SeedLocal7(), SeedLocal8(), SeedLocal9(), SeedLocal10(),)


class SeedLocal0:
    """Seeded same-module peer."""

    def ping(self):
        return 0


class SeedLocal1:
    """Seeded same-module peer."""

    def ping(self):
        return 1


class SeedLocal2:
    """Seeded same-module peer."""

    def ping(self):
        return 2


class SeedLocal3:
    """Seeded same-module peer."""

    def ping(self):
        return 3


class SeedLocal4:
    """Seeded same-module peer."""

    def ping(self):
        return 4


class SeedLocal5:
    """Seeded same-module peer."""

    def ping(self):
        return 5


class SeedLocal6:
    """Seeded same-module peer."""

    def ping(self):
        return 6


class SeedLocal7:
    """Seeded same-module peer."""

    def ping(self):
        return 7


class SeedLocal8:
    """Seeded same-module peer."""

    def ping(self):
        return 8


class SeedLocal9:
    """Seeded same-module peer."""

    def ping(self):
        return 9


class SeedLocal10:
    """Seeded same-module peer."""

    def ping(self):
        return 10

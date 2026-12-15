"""Order service: the business logic of placing an order.

Holds the rules that combine the domain entities and the repository.
"""

from typing import Iterable

from model_order import Order, OrderLine
from model_repository import OrderRepository


class OrderService:
    """Coordinates order creation, validation and persistence."""

    MAX_TOTAL_CENTS = 5_000_00

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def place_order(
        self,
        order_id: str,
        customer_id: str,
        items: Iterable[tuple[str, int, int]],
    ) -> Order:
        """Build, validate and persist a new order.

        ``items`` is an iterable of (sku, unit_price_cents, quantity) tuples.
        Raises ValueError when the resulting order violates business rules.
        """
        order = Order(order_id=order_id, customer_id=customer_id)
        for sku, unit_price_cents, quantity in items:
            order.add_line(OrderLine(sku, unit_price_cents, quantity))

        if order.is_empty():
            raise ValueError("an order must contain at least one line")
        if order.total_cents() > self.MAX_TOTAL_CENTS:
            raise ValueError("order total exceeds the allowed limit")

        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order:
        """Fetch an existing order or raise ValueError if unknown."""
        order = self._repository.get(order_id)
        if order is None:
            raise ValueError(f"unknown order: {order_id}")
        return order
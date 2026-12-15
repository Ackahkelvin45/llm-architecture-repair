"""Application layer: orchestrates domain entities using core-defined
port interfaces only. This module must never import adapters."""

from typing import List
from core_domain import Order, OrderItem, OrderRepository, OrderStatus


class OrderService:
    """Business logic for placing and managing orders.

    This is the primary application service of the hexagon. It depends
    only on the abstract OrderRepository interface declared in
    core_domain, never on a concrete adapter.
    """

    def __init__(self, repository: OrderRepository):
        self._repository = repository

    def place_order(self, customer_name: str, raw_items: List[dict]) -> Order:
        """Validate input, build the domain entity and persist it."""
        if not customer_name:
            raise ValueError("customer_name is required")

        items = [
            OrderItem(
                sku=raw["sku"],
                quantity=raw["quantity"],
                unit_price=raw["unit_price"],
            )
            for raw in raw_items
        ]

        order = Order(customer_name=customer_name, items=items)

        if order.total <= 0:
            order.reject()
        else:
            order.confirm()

        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order:
        order = self._repository.get(order_id)
        if order is None:
            raise KeyError(f"No order found with id {order_id}")
        return order

    def list_orders(self) -> List[Order]:
        return self._repository.list_all()
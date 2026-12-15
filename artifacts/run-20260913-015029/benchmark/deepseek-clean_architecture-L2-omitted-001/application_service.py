"""Application layer: orchestration and business rules for order placement."""

from typing import List

from domain_entity import Order, OrderItem
from infrastructure_store import InMemoryOrderStore


class OrderService:
    """Holds the business logic for placing orders."""

    MIN_TOTAL = 1.0

    def __init__(self, store: InMemoryOrderStore) -> None:
        self._store = store

    def place_order(self, customer_id: str, items: List[OrderItem]) -> Order:
        """Validate, price, and persist a new order."""
        if not customer_id:
            raise ValueError("customer_id is required")
        if not items:
            raise ValueError("an order must contain at least one item")

        order = Order(customer_id=customer_id, items=items)
        if order.total < self.MIN_TOTAL:
            raise ValueError("order total is below the minimum amount")

        self._store.save(order)
        return order
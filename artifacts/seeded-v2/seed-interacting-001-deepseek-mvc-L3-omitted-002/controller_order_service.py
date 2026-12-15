"""Application service holding the order-placement business logic.

The service sits between the controller and the domain model: it fetches
ids, validates business preconditions, constructs aggregates, and saves
them through the repository.
"""

from typing import Dict, Iterable, List

from model_order import Order
from model_order_repository import OrderRepository


class OrderService:
    """Business logic for creating, fetching, and listing orders."""

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def place_order(self, customer_id: str, items: Iterable[Dict]) -> Order:
        """Create and persist a new order for the given customer.

        Raises:
            ValueError: if any item is malformed or has invalid values.
        """
        order = Order(order_id=self._repository.next_id(), customer_id=customer_id)
        for item in items:
            try:
                sku = item["sku"]
                quantity = int(item["quantity"])
                unit_price_cents = int(item["unit_price_cents"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"invalid item {item!r}: {exc}") from exc
            order.add_line(sku, quantity, unit_price_cents)

        if order.is_empty():
            raise ValueError("order must contain at least one line")

        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order | None:
        """Return the order with the given id if it exists."""
        return self._repository.get(order_id)

    def list_orders(self) -> List[Order]:
        """Return every order currently known to the repository."""
        return self._repository.list_all()
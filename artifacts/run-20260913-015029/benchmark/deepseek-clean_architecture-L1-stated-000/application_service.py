"""Application layer: orchestration of the order-placement use case.

This module coordinates domain logic and infrastructure ports. It may
import the domain and infrastructure layers, but never the presentation
layer.
"""

from typing import List, Optional, Tuple

from domain_entity import Order
from infrastructure_store import OrderRepository


class OrderService:
    """Business use case for placing and retrieving orders.

    Holds the application logic: it validates inputs at the use-case
    boundary, constructs domain entities, and persists them through the
    repository port.
    """

    def __init__(self, repository: OrderRepository) -> None:
        """Inject the repository port used to persist orders."""
        self._repository = repository

    def place_order(
        self,
        customer_id: str,
        items: List[Tuple[str, int, float]],
    ) -> str:
        """Create, price, and persist a new order; return its identifier."""
        if not customer_id:
            raise ValueError("customer_id must not be empty")
        if not items:
            raise ValueError("an order must contain at least one item")

        order = Order(customer_id=customer_id)

        for sku, quantity, unit_price in items:
            order.add_line_item(sku=sku, quantity=quantity, unit_price=unit_price)

        self._repository.save(order)
        return order.order_id

    def get_order(self, order_id: str) -> Optional[Order]:
        """Fetch a single order by identifier, or None if absent."""
        if not order_id:
            raise ValueError("order_id must not be empty")
        return self._repository.find_by_id(order_id)
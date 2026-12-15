"""Infrastructure layer: in-memory implementation of the OrderRepository port."""

from typing import Dict

from domain_entity import DomainError, Order
from domain_repository import OrderRepository


class InMemoryOrderStore(OrderRepository):
    """Simple in-memory adapter implementing the OrderRepository interface."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order keyed by its id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order:
        """Return a stored order, raising DomainError when absent."""
        try:
            return self._orders[order_id]
        except KeyError as exc:
            raise DomainError(f"Order {order_id} not found") from exc
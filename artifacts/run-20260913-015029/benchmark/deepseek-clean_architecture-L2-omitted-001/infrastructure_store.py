"""Infrastructure layer: persistence adapters for the domain."""

from typing import Dict

from domain_entity import Order


class InMemoryOrderStore:
    """An in-memory implementation of an order repository."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist an order keyed by its id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order:
        """Retrieve an order by id, raising if it is missing."""
        try:
            return self._orders[order_id]
        except KeyError as exc:
            raise KeyError(f"no order with id {order_id}") from exc

    def list_all(self) -> list:
        """Return every stored order."""
        return list(self._orders.values())
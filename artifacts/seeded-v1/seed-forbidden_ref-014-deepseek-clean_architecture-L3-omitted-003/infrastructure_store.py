"""Infrastructure layer: concrete in-memory persistence adapter."""
from domain_entity import Order


class InMemoryOrderRepository:
    """A simple in-process store standing in for a real database."""

    def __init__(self) -> None:
        self._orders: "dict[str, Order]" = {}
        self._sequence = 0

    def next_id(self) -> str:
        """Generate a monotonically increasing order identifier."""
        self._sequence += 1
        return f"ORD-{self._sequence:05d}"

    def add(self, order: Order) -> None:
        """Persist an order under its identifier."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> "Order | None":
        """Fetch an order by identifier, or None when absent."""
        return self._orders.get(order_id)

    def count(self) -> int:
        """Return the number of stored orders."""
        return len(self._orders)

    def all_records(self) -> "list[dict]":
        """Return every stored order as a serialised record."""
        return [order.as_record() for order in self._orders.values()]
"""Outbound persistence adapter. Depends only on core-defined interfaces."""
from core_order import Order, OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """properties: stateful
    An in-memory implementation of the order repository port.
    """

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def find(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)
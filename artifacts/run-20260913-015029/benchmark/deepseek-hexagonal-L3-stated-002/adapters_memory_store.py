from core_entity import Order, OrderRepositoryProtocol


class InMemoryOrderRepository(OrderRepositoryProtocol):
    """Dictionary-backed store satisfying the core persistence port.

    properties: stateful
    """

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store the order keyed by its id."""
        self._orders[order.order_id] = order

    def find(self, order_id: str) -> Order | None:
        """Return the stored order, or None."""
        return self._orders.get(order_id)
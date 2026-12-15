"""
Persistence adapter implementing the core-defined order repository port.

properties: stateful
"""


class InMemoryOrderRepository:
    """
    In-memory implementation of the outbound order repository port.

    properties: stateful
    """

    def __init__(self):
        self._orders = {}

    def save(self, order) -> None:
        """Store the order keyed by its identifier."""
        self._orders[order.order_id] = order

    def find(self, order_id: str):
        """Look up an order by identifier."""
        return self._orders.get(order_id)
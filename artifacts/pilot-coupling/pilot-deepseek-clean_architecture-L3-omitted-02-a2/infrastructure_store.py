"""In-memory persistence adapters implementing domain ports."""

from domain_repository import OrderRepository


class InMemoryOrderStore(OrderRepository):
    """A simplistic in-memory order repository."""

    def __init__(self):
        self._orders = {}

    def save(self, order):
        """Store the order keyed by its identifier."""
        self._orders[order.id] = order
        return order

    def get(self, order_id: str):
        """Look up an order by identifier."""
        return self._orders.get(order_id)

    def list_by_customer(self, customer_id: str):
        """Return every order that belongs to the given customer."""
        return [o for o in self._orders.values() if o.customer_id == customer_id]
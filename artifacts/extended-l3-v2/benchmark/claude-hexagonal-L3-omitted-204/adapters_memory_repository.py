"""Driven adapter implementing OrderRepositoryPort using an in-memory dict."""

from ports_repository import OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """A simple, non-persistent order repository backed by a dictionary."""

    def __init__(self):
        self._store = {}

    def save(self, order):
        """Store the order keyed by its id."""
        self._store[order.id] = order

    def get(self, order_id):
        """Return the order with the given id, or None."""
        return self._store.get(order_id)

    def list_by_customer(self, customer_id):
        """Return all stored orders matching the given customer id."""
        return [o for o in self._store.values() if o.customer_id == customer_id]
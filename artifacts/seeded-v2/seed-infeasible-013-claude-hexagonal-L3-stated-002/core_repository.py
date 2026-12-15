"""Core-defined output port (repository interface) for order persistence."""

from core_domain import Order


class OrderRepositoryInterface:
    """Abstract repository interface defined by the core, implemented by adapters.

    properties: interface
    """

    def save(self, order: Order) -> None:
        """Persist an order."""
        raise NotImplementedError

    def get(self, order_id: str):
        """Retrieve an order by id."""
        raise NotImplementedError

    def list_all(self):
        """Return all stored orders."""
        raise NotImplementedError
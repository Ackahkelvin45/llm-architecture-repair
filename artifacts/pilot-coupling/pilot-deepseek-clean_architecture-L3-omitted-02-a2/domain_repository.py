"""Abstract repository contracts owned by the domain layer."""


class OrderRepository:
    """Port describing persistence operations for orders."""

    def save(self, order):
        """Persist the given order."""
        raise NotImplementedError

    def get(self, order_id: str):
        """Retrieve an order by its identifier or return None."""
        raise NotImplementedError

    def list_by_customer(self, customer_id: str):
        """Return all orders belonging to a customer."""
        raise NotImplementedError
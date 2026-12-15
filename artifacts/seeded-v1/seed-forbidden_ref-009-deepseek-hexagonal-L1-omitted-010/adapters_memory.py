"""Driven adapters: in-memory implementations of the outbound ports.

These are swappable infrastructure details. The core never imports them
directly; only the composition root wires them in.
"""

from ports_repository import OrderRepository, PaymentGateway


class InMemoryOrderRepository(OrderRepository):
    """Stores orders in a process-local dictionary, keyed by order id."""

    def __init__(self):
        """Initialise an empty order store."""
        self._store = {}

    def save(self, order) -> None:
        """Persist an order aggregate in memory."""
        self._store[order.order_id] = order

    def get(self, order_id: str):
        """Return the stored order or None when it does not exist."""
        return self._store.get(order_id)


class AlwaysApprovePaymentGateway(PaymentGateway):
    """A stub payment gateway that approves every charge.

    Useful for local development and tests; a real adapter would call an
    external payment provider here.
    """

    def charge(self, customer_id: str, amount_cents: int) -> bool:
        """Approve any charge above zero cents."""
        return amount_cents > 0
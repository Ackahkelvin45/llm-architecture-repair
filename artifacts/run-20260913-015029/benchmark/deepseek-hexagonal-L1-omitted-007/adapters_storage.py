"""Driven adapter: in-memory implementation of the order repository port."""

from core_entity import Order
from ports_interfaces import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """Stores orders in a dictionary keyed by order id."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist the order in memory."""
        self._orders[order.order_id] = order

    def find_by_id(self, order_id: str) -> Order | None:
        """Return the stored order or None when unknown."""
        return self._orders.get(order_id)


class FakePaymentGateway:
    """A payment gateway that approves every charge and mints references."""

    def __init__(self) -> None:
        self._counter = 0
        self.charges: list[tuple[str, float]] = []

    def charge(self, customer_id: str, amount: float) -> str:
        """Record the charge and return a synthetic payment reference."""
        self._counter += 1
        self.charges.append((customer_id, amount))
        return f"PAY-{self._counter:04d}"
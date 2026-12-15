"""Application service holding the business logic for placing orders.

The service depends only on entities and ports, not on concrete adapters.
"""

from core_entities import Order, OrderLine
from ports_interfaces import (
    NotificationPort,
    OrderRepositoryPort,
    PaymentGatewayPort,
)


class OrderPlacementService:
    """Orchestrates the order placement use case."""

    def __init__(
        self,
        repository: OrderRepositoryPort,
        payments: PaymentGatewayPort,
        notifications: NotificationPort,
    ) -> None:
        self._repository = repository
        self._payments = payments
        self._notifications = notifications

    def create_order(self, order_id: str, customer_id: str) -> Order:
        """Create and persist a new draft order."""
        order = Order(order_id, customer_id)
        self._repository.save(order)
        return order

    def add_line_to_order(
        self, order_id: str, sku: str, quantity: int, unit_price_cents: int
    ) -> Order:
        """Add a line to an existing draft order and persist the change."""
        order = self._load_order(order_id)
        from core_entities import Money

        order.add_line(OrderLine(sku, quantity, Money(unit_price_cents)))
        self._repository.save(order)
        return order

    def place_order(self, order_id: str) -> Order:
        """Place the order: charge the customer, persist, and notify."""
        order = self._load_order(order_id)
        total = order.total()
        self._payments.charge(
            order.customer_id, total.amount_cents, total.currency
        )
        order.place()
        self._repository.save(order)
        self._notifications.notify_order_placed(order.customer_id, order.order_id)
        return order

    def _load_order(self, order_id: str) -> Order:
        order = self._repository.find_by_id(order_id)
        if order is None:
            raise ValueError(f"order {order_id!r} not found")
        return order
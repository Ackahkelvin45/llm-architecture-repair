"""Application service orchestrating the core use cases.

The OrderService holds the business logic and talks only to the ports.
It has no imports from adapters or infrastructure.
"""
from typing import Optional

from core_entity import Order, OrderLine
from ports_repository import OrderRepositoryPort, PaymentGatewayPort


class OrderService:
    """Business logic for placing orders and collecting payment."""

    def __init__(self, repository: OrderRepositoryPort, payments: PaymentGatewayPort):
        """Wire the service with its repository and payment ports."""
        self._repository = repository
        self._payments = payments

    def create_order(self, order_id: str, customer_id: str) -> Order:
        """Create and persist a new empty order."""
        order = Order(order_id=order_id, customer_id=customer_id)
        self._repository.save(order)
        return order

    def add_item(
        self,
        order_id: str,
        product_id: str,
        unit_price_cents: int,
        quantity: int,
    ) -> Order:
        """Add a line item to an existing order and persist the change."""
        order = self._require_order(order_id)
        order.add_line(OrderLine(product_id, unit_price_cents, quantity))
        self._repository.save(order)
        return order

    def place_order(self, order_id: str) -> str:
        """Charge the customer for the order and mark it paid.

        Returns the payment confirmation id.
        """
        order = self._require_order(order_id)
        if not order.lines:
            raise ValueError("cannot place an order with no items")
        confirmation = self._payments.charge(
            order.customer_id, order.total_cents()
        )
        order.mark_paid()
        self._repository.save(order)
        return confirmation

    def _require_order(self, order_id: str) -> Order:
        """Fetch an order or raise if it does not exist."""
        order: Optional[Order] = self._repository.get_by_id(order_id)
        if order is None:
            raise ValueError(f"order {order_id!r} not found")
        return order
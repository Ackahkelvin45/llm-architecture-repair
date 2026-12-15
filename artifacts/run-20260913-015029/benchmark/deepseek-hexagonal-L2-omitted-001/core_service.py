"""Application service containing the business logic for placing orders."""

from __future__ import annotations

from typing import Optional

from core_entity import Money, Order
from ports_contracts import OrderNotifier, OrderRepository, PaymentGateway


class OrderPlacementService:
    """Coordinates domain logic and outbound ports to place a customer order."""

    def __init__(
        self,
        repository: OrderRepository,
        payments: PaymentGateway,
        notifier: OrderNotifier,
    ) -> None:
        self._repository = repository
        self._payments = payments
        self._notifier = notifier

    def create_draft(self, customer_id: str) -> Order:
        """Create and persist a new empty draft order for a customer."""
        order = Order(order_id=self._repository.next_id(), customer_id=customer_id)
        self._repository.save(order)
        return order

    def add_item(
        self,
        order_id: str,
        product_id: str,
        quantity: int,
        unit_price_cents: int,
        currency: str = "USD",
    ) -> Order:
        """Add an item to an existing draft order and persist the change."""
        order = self._require_order(order_id)
        order.add_line(product_id, quantity, Money(unit_price_cents, currency))
        self._repository.save(order)
        return order

    def place_order(self, order_id: str) -> Order:
        """Place an order: validate, charge payment, persist and notify."""
        order = self._require_order(order_id)
        order.place()
        total = order.total()
        reference = self._payments.charge(
            order.customer_id, total.amount, total.currency
        )
        self._repository.save(order)
        self._notifier.order_placed(order, reference)
        return order

    def get_order(self, order_id: str) -> Optional[Order]:
        """Return an order by id, or None when it does not exist."""
        return self._repository.get(order_id)

    def _require_order(self, order_id: str) -> Order:
        order = self._repository.get(order_id)
        if order is None:
            raise ValueError(f"Order {order_id} not found")
        return order
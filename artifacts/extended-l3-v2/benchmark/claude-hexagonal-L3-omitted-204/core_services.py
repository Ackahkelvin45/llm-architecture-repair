"""Application service holding the business logic of the order hexagon."""

import uuid

from core_domain import Order, OrderItem, OrderStatus
from core_exceptions import OrderNotFoundError, InvalidOrderError, PaymentFailedError
from ports_repository import OrderRepositoryPort
from ports_notification import NotificationPort
from ports_payment import PaymentPort


class OrderService:
    """Coordinates order placement, cancellation and lookup using ports only."""

    def __init__(self, repository: OrderRepositoryPort, notifier: NotificationPort,
                 payment: PaymentPort):
        self._repository = repository
        self._notifier = notifier
        self._payment = payment

    def place_order(self, customer_id: str, items: list) -> Order:
        """Create a new order, charge for it, persist it and notify."""
        if not items:
            raise InvalidOrderError("Order must contain at least one item")

        order_items = [
            OrderItem(
                product_id=raw["product_id"],
                quantity=raw["quantity"],
                unit_price=raw["unit_price"],
            )
            for raw in items
        ]
        order = Order(order_id=str(uuid.uuid4()), customer_id=customer_id, items=order_items)

        try:
            charged = self._payment.charge(order)
        except Exception as exc:  # pragma: no cover - defensive
            order.mark_failed()
            self._repository.save(order)
            raise PaymentFailedError(str(exc)) from exc

        if not charged:
            order.mark_failed()
            self._repository.save(order)
            raise PaymentFailedError("Payment gateway declined the charge")

        order.mark_paid()
        self._repository.save(order)
        self._notifier.notify_order_placed(order)
        return order

    def get_order(self, order_id: str) -> Order:
        """Look up a single order by id or raise if not found."""
        order = self._repository.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return order

    def cancel_order(self, order_id: str) -> Order:
        """Cancel a previously paid order, issuing a refund."""
        order = self.get_order(order_id)
        if order.status != OrderStatus.PAID:
            raise InvalidOrderError("Only paid orders can be cancelled")
        self._payment.refund(order)
        order.mark_cancelled()
        self._repository.save(order)
        self._notifier.notify_order_cancelled(order)
        return order

    def list_orders_for_customer(self, customer_id: str) -> list:
        """Return all orders belonging to the given customer."""
        return self._repository.list_by_customer(customer_id)
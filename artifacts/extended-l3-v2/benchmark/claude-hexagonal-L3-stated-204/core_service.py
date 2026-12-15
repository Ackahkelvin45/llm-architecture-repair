"""Core application service implementing the order placement use case."""

import uuid
from typing import List, Dict

from core_domain import Order, OrderItem, Money, OrderRepository
from core_exceptions import OrderValidationError, PaymentDeclinedError
from ports_payment import PaymentGateway
from ports_notification import NotificationService


class OrderService:
    """
    Core application service holding the business logic for placing and
    querying customer orders.
    """

    def __init__(
        self,
        repository: OrderRepository,
        payment_gateway: PaymentGateway,
        notification_service: NotificationService,
    ):
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notification_service = notification_service

    def place_order(self, customer_id: str, items_data: List[Dict]) -> Order:
        if not customer_id:
            raise OrderValidationError("customer_id is required")
        if not items_data:
            raise OrderValidationError("At least one item is required")

        items = []
        for entry in items_data:
            try:
                unit_price = Money(entry["unit_price"])
                item = OrderItem(
                    product_id=entry["product_id"],
                    quantity=entry["quantity"],
                    unit_price=unit_price,
                )
            except (KeyError, ValueError) as exc:
                raise OrderValidationError(f"Invalid item data: {exc}") from exc
            items.append(item)

        order = Order(order_id=str(uuid.uuid4()), customer_id=customer_id, items=items)
        total = order.total()

        try:
            self._payment_gateway.charge(order.order_id, total.amount)
        except PaymentDeclinedError:
            raise
        except Exception as exc:
            raise PaymentDeclinedError(f"Payment failed: {exc}") from exc

        order.mark_paid()
        self._repository.save(order)
        self._notification_service.notify_order_placed(order.order_id, customer_id)
        return order

    def get_order(self, order_id: str) -> Order:
        return self._repository.get(order_id)

    def list_orders(self) -> List[Order]:
        return self._repository.list_all()
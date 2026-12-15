"""Application/business logic for the order placement feature (core layer).

Implements the OrderPlacementPort using core domain objects and depends on
the core-defined repository interface plus an output port for
notifications. This module must never import the adapters layer.
"""

from typing import Any, Dict, List

from core_domain import Order, OrderItem, Money
from core_exceptions import OrderValidationError
from core_repository import OrderRepositoryInterface
from ports_input import OrderPlacementPort
from ports_output import NotificationPort


class OrderService(OrderPlacementPort):
    """Coordinates order placement business rules.

    This is the primary business logic class of the application. It
    validates input, builds domain objects, persists them through the
    repository interface, and emits notifications through the output
    port.
    """

    def __init__(self, repository: OrderRepositoryInterface, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def place_order(self, customer_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not customer_id:
            raise OrderValidationError("customer_id is required")
        if not items:
            raise OrderValidationError("An order requires at least one item")

        order_items = []
        for raw_item in items:
            try:
                product_id = raw_item["product_id"]
                quantity = int(raw_item["quantity"])
                unit_price = Money(raw_item["unit_price"], raw_item.get("currency", "USD"))
            except (KeyError, ValueError) as exc:
                raise OrderValidationError(f"Invalid item data: {exc}") from exc
            order_items.append(OrderItem(product_id, quantity, unit_price))

        order_id = self._repository.next_identity()
        order = Order(order_id, customer_id, order_items)
        order.mark_placed()
        self._repository.save(order)

        self._notifier.notify(
            event="order_placed",
            payload={
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "total": order.total_amount().amount,
                "currency": order.total_amount().currency,
            },
        )

        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "total_amount": order.total_amount().amount,
            "currency": order.total_amount().currency,
        }
"""Core application service implementing the order placement business logic."""

from core_domain import Order, OrderItem
from core_interfaces import (
    OrderRepositoryInterface,
    PaymentGatewayInterface,
    NotificationInterface,
)


class OrderPlacementError(Exception):
    """Raised when an order fails business validation before placement."""


class OrderService:
    """Coordinates domain entities and core interfaces to place orders.

    properties: stateless
    """

    def __init__(
        self,
        repository: OrderRepositoryInterface,
        payment_gateway: PaymentGatewayInterface,
        notifier: NotificationInterface,
    ):
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notifier = notifier

    def place_order(self, order_id, customer_id, item_specs):
        if not item_specs:
            raise OrderPlacementError("Order must contain at least one item")

        items = [
            OrderItem(spec["product_id"], spec["quantity"], spec["unit_price"])
            for spec in item_specs
        ]
        order = Order(order_id, customer_id, items)
        total = order.total()

        charged = self._payment_gateway.charge(customer_id, total)
        if charged:
            order.mark_paid()
            self._notifier.notify(
                customer_id, f"Order {order_id} placed successfully, total {total}"
            )
        else:
            order.mark_failed()
            self._notifier.notify(customer_id, f"Order {order_id} payment failed")

        self._repository.save(order)
        return order

    def get_order(self, order_id):
        return self._repository.find_by_id(order_id)
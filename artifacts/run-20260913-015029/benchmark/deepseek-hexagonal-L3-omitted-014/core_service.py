"""Application service orchestrating the order placement use case.

The service depends only on the domain and on ports, never on a
concrete adapter. This is the heart of the hexagon.
"""

from core_order import Order, OrderLine
from ports_interface import (
    DiscountGatewayPort,
    NotificationPort,
    OrderRepositoryPort,
)


class OrderService:
    """Coordinates confirming an order, pricing it, and storing it."""

    def __init__(
        self,
        repository: OrderRepositoryPort,
        discounts: DiscountGatewayPort,
        notifications: NotificationPort,
    ) -> None:
        self._repository = repository
        self._discounts = discounts
        self._notifications = notifications

    def place_order(
        self,
        customer_id: str,
        items: list[tuple[str, int, float]],
    ) -> dict:
        """Place an order from raw item tuples and return a result dict."""
        order = Order(customer_id=customer_id)
        for sku, quantity, unit_price in items:
            order.add_line(OrderLine(sku, quantity, unit_price))

        subtotal = order.total
        payable = self._discounts.apply_discount(customer_id, subtotal)

        order.confirm()
        order_id = self._repository.save(order)
        self._notifications.order_placed(customer_id, order_id)

        return {
            "order_id": order_id,
            "customer_id": customer_id,
            "subtotal": subtotal,
            "payable": payable,
            "lines": len(order.lines),
        }
"""Application service implementing order placement use cases."""

from __future__ import annotations

from core_domain import Order, OrderLine
from ports_interfaces import OrderRepositoryPort, PaymentGatewayPort, OrderServicePort


class OrderService(OrderServicePort):
    """Business logic orchestrating order creation, charging and storage."""

    def __init__(
        self,
        repository: OrderRepositoryPort,
        payment_gateway: PaymentGatewayPort,
    ) -> None:
        """Wire the service with its driven ports."""
        self._repository = repository
        self._payment_gateway = payment_gateway

    def place_order(
        self,
        order_id: str,
        customer_id: str,
        items: list[tuple[str, int, float]],
    ) -> float:
        """Create, charge and persist an order, returning the total charged."""
        order = Order(order_id, customer_id)
        for sku, quantity, unit_price in items:
            order.add_line(OrderLine(sku, quantity, unit_price))

        total = order.total()
        self._payment_gateway.charge(customer_id, total)
        order.place()
        self._repository.save(order)
        return total

    def get_order_total(self, order_id: str) -> float:
        """Look up an existing order and return its total."""
        order = self._repository.find_by_id(order_id)
        if order is None:
            raise LookupError(f"order {order_id} not found")
        return order.total()
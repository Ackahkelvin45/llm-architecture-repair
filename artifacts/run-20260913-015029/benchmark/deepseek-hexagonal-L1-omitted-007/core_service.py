"""Application service holding the order placement use cases.

This class orchestrates domain objects and talks to the outside world only
through the ports it is given by the composition root.
"""

from core_entity import Order, OrderLine
from ports_interfaces import OrderRepository, PaymentGateway


class OrderService:
    """Use case implementation for placing and retrieving orders."""

    def __init__(
        self,
        repository: OrderRepository,
        payment_gateway: PaymentGateway,
    ) -> None:
        self._repository = repository
        self._payment_gateway = payment_gateway

    def place_order(self, order_id: str, customer_id: str, items: list) -> dict:
        """Create, price, charge and persist an order for the customer."""
        order = Order(order_id, customer_id)
        for item in items:
            order.add_line(
                OrderLine(
                    sku=item["sku"],
                    quantity=item["quantity"],
                    unit_price=item["unit_price"],
                )
            )

        total = order.total()
        reference = self._payment_gateway.charge(customer_id, total)
        order.place()
        self._repository.save(order)

        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total": total,
            "payment_reference": reference,
            "status": "placed",
        }

    def get_order(self, order_id: str) -> dict | None:
        """Return a summary of a previously stored order, if it exists."""
        order = self._repository.find_by_id(order_id)
        if order is None:
            return None
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total": order.total(),
            "lines": len(order.lines),
            "placed": order.placed,
        }
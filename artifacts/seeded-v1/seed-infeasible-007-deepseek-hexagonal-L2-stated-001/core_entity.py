"""Core domain entities and domain services for order placement.

This module is the innermost layer of the hexagon. It contains only
business rules and knows nothing about ports or adapters.
"""


class Order:
    """A customer order aggregate.

    properties: stateful
    """

    def __init__(self, order_id: str, customer_id: str, total_cents: int) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self.total_cents = total_cents
        self.status = "new"

    def confirm(self) -> None:
        """Transition the order to the confirmed state."""
        if self.status != "new":
            raise ValueError(f"cannot confirm order in state {self.status}")
        self.status = "confirmed"

    def cancel(self) -> None:
        """Transition the order to the cancelled state."""
        if self.status == "cancelled":
            raise ValueError("order already cancelled")
        self.status = "cancelled"

    def is_same_customer(self, customer_id: str) -> bool:
        return self.customer_id == customer_id


class OrderService:
    """Domain service holding the core business logic for orders."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def place_order(
        self, order_id: str, customer_id: str, total_cents: int
    ) -> "Order":
        """Validate and register a new order."""
        if not order_id or not customer_id:
            raise ValueError("order_id and customer_id are required")
        if total_cents <= 0:
            raise ValueError("order total must be positive")
        if order_id in self._orders:
            raise ValueError(f"duplicate order id {order_id}")

        order = Order(order_id=order_id, customer_id=customer_id, total_cents=total_cents)
        order.confirm()
        self._orders[order_id] = order
        return order

    def cancel_order(self, order_id: str, customer_id: str) -> "Order":
        """Cancel an existing order, enforcing ownership."""
        order = self._orders.get(order_id)
        if order is None:
            raise KeyError(f"unknown order {order_id}")
        if not order.is_same_customer(customer_id):
            raise PermissionError("customer does not own this order")
        order.cancel()
        return order

    def get_order(self, order_id: str) -> "Order":
        order = self._orders.get(order_id)
        if order is None:
            raise KeyError(f"unknown order {order_id}")
        return order
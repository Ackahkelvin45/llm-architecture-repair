"""Driving adapter: a thin API facade over the OrderService driving port."""

from ports_interfaces import OrderServicePort


class OrderApi:
    """Exposes order use cases to callers such as a web layer or CLI."""

    def __init__(self, order_service: OrderServicePort) -> None:
        self._service = order_service

    def post_orders(self, payload: dict) -> dict:
        """Handle a request to place an order from a plain dictionary payload."""
        return self._service.place_order(
            order_id=payload["order_id"],
            customer_id=payload["customer_id"],
            items=payload["items"],
        )

    def get_orders(self, order_id: str) -> dict:
        """Handle a request to read an order, raising KeyError if missing."""
        result = self._service.get_order(order_id)
        if result is None:
            raise KeyError(f"order {order_id} not found")
        return result
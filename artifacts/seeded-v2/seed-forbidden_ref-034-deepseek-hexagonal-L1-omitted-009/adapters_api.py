"""Driving adapter exposing order placement over a simple call surface.

This adapter translates an application-level request into a call on the
inbound port and returns a plain result object. A real deployment would
back this with an HTTP framework, but plain Python keeps it runnable.
"""

from ports_driver import PlaceOrderUseCase


class OrderApiAdapter(PlaceOrderUseCase):
    """Driving adapter that delegates order placement to the domain service."""

    def __init__(self, order_service) -> None:
        self._order_service = order_service

    def place_order(self, order_id: str, customer_id: str, items):
        """Handle a placement request and return a response dictionary."""
        order = self._order_service.place_order(order_id, customer_id, items)
        return {
            "status": "placed",
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total_units": order.total_units,
        }
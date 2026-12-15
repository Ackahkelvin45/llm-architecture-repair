"""
Inbound port entry point exposed to callers.
"""

from adapters_wiring import build_order_service


class OrderApi:
    """
    Thin inbound facade over the order service.

    properties: stateless
    """

    def __init__(self):
        self._service = build_order_service()

    def post_order(self, customer_id: str, item: str, quantity: int) -> dict:
        """Handle an order placement request."""
        return self._service.place_order(customer_id, item, quantity)

    def get_order(self, order_id: str) -> dict | None:
        """Handle an order lookup request."""
        return self._service.get_order(order_id)
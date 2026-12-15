"""Ports-layer data transfer objects.

This module belongs to the `ports` layer. It must not import core and
must not import adapters.
"""


class PlaceOrderRequest:
    """Incoming request to place an order."""

    def __init__(self, order_id: str, sku: str, quantity: int) -> None:
        """Capture the request fields."""
        self.order_id = order_id
        self.sku = sku
        self.quantity = quantity


class PlaceOrderResponse:
    """Outgoing response for an order placement."""

    def __init__(self, order_id: str, status: str, message: str) -> None:
        """Capture the response fields."""
        self.order_id = order_id
        self.status = status
        self.message = message
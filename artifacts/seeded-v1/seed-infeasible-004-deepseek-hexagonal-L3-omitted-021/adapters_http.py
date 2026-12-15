"""Inbound adapter that drives the place-order use case.

The adapter knows about the inbound port abstraction only; it never
touches the concrete domain service or the outbound adapters.
"""

from ports_interfaces import PlaceOrderUseCasePort


class OrderHttpController:
    """Inbound adapter exposing order placement to a caller.

    ``place`` behaves like a transport handler: it returns a
    (status_code, body) pair instead of raising for expected errors.
    """

    def __init__(self, use_case: PlaceOrderUseCasePort) -> None:
        """Store the inbound port used by this adapter."""
        self._use_case = use_case

    def place(self, order_id: str, sku: str, quantity: int):
        """Handle a place-order request and return a transport response."""
        try:
            order = self._use_case.place_order(order_id, sku, quantity)
        except ValueError as exc:
            return 400, {"error": str(exc)}
        return 201, {
            "order_id": order.order_id,
            "sku": order.sku,
            "quantity": order.quantity,
            "placed": order.placed,
        }
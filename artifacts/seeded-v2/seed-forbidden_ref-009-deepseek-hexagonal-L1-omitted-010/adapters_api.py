"""Driving adapter: a thin API layer that translates requests into core calls.

It knows nothing about persistence or payments; it only speaks to the
OrderService from the core.
"""


class OrderApi:
    """HTTP-agnostic API facade exposing order placement as methods."""

    def __init__(self, order_service):
        """Inject the core OrderService this adapter drives."""
        self._service = order_service

    def create_order(self, payload: dict) -> dict:
        """Accept a request payload and return a serialisable response dict."""
        order = self._service.place_order(
            order_id=payload["order_id"],
            customer_id=payload["customer_id"],
            raw_items=payload["items"],
        )
        return {
            "order_id": order.order_id,
            "status": order.status,
            "total_cents": order.total_cents(),
        }

    def fetch_order(self, order_id: str) -> dict:
        """Return a serialised view of an existing order."""
        order = self._service.get_order(order_id)
        if order is None:
            return {"error": "not_found", "order_id": order_id}
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "total_cents": order.total_cents(),
        }
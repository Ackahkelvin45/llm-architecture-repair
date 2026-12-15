"""Presentation helpers for orders.

The view converts domain objects into payloads suitable for transport.
It performs no business logic of its own.
"""

from model_order import Order


class OrderView:
    """Renders Order aggregates as plain serialisable dictionaries."""

    def render(self, order: Order) -> dict:
        """Render a single order into an API-ready payload."""
        return order.to_dict()

    def render_many(self, orders: list[Order]) -> list[dict]:
        """Render a collection of orders."""
        return [order.to_dict() for order in orders]

    def render_error(self, message: str) -> dict:
        """Render a standard error payload."""
        return {"error": message}

    def render_success(self, message: str, order: Order | None = None) -> dict:
        """Render a success payload, optionally including an order."""
        payload = {"status": "ok", "message": message}
        if order is not None:
            payload["order"] = order.to_dict()
        return payload
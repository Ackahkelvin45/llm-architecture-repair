"""Primary adapter exposing an HTTP-style request handler over the core.

It translates loosely-typed "requests" into core service calls and back into
response dictionaries, keeping the framework concern at the edge.
"""

from core_service import OrderService


class OrderApiAdapter:
    """Primary adapter turning request dictionaries into service calls."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def handle(self, request: dict) -> dict:
        """Route a request dict to the appropriate service method."""
        action = request.get("action")
        try:
            if action == "place_order":
                order = self._service.place_order(
                    request["customer"], request["items"]
                )
                return self._to_response(order)
            if action == "get_order":
                order = self._service.get_order(request["order_id"])
                if order is None:
                    return {"error": "not found"}
                return self._to_response(order)
            if action == "list_orders":
                return {
                    "orders": [self._to_response(o)
                               for o in self._service.list_orders()]
                }
            return {"error": f"unknown action: {action}"}
        except (KeyError, ValueError) as exc:
            return {"error": str(exc)}

    @staticmethod
    def _to_response(order) -> dict:
        """Serialise an Order entity into a plain response dictionary."""
        return {
            "order_id": order.order_id,
            "customer": order.customer,
            "status": order.status,
            "total": order.total(),
            "lines": [
                {
                    "product": line.product,
                    "quantity": line.quantity,
                    "unit_price": line.unit_price,
                    "subtotal": line.subtotal(),
                }
                for line in order.lines
            ],
        }
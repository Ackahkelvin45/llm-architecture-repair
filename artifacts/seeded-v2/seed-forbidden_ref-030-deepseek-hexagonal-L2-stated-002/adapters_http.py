"""Driving adapter exposing the order placement use case.

This adapter carries the stateful property, so it must not import the ports
layer directly; it depends only on core-defined interfaces (duck typing).
"""


class HttpOrderAdapter:
    """Translate simple request dicts into core OrderService calls.

    properties: stateful
    """

    def __init__(self, order_service) -> None:
        self._order_service = order_service

    def handle_place_order(self, request: dict) -> dict:
        try:
            order = self._order_service.place_order(
                order_id=request["order_id"],
                customer_id=request["customer_id"],
                items=[(i["sku"], i["quantity"]) for i in request["items"]],
            )
        except Exception as exc:  # translate domain errors into http-ish result
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "order_id": order.order_id,
            "total_cents": order.total_cents,
            "order_status": order.status,
        }
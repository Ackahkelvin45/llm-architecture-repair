"""Inbound adapter: a thin HTTP-like entry point for order placement."""

from core_service import OrderService


class OrderController:
    """Translates a raw request dict into a call on the service."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def handle_place_order(self, request: dict) -> dict:
        """Validate the request shape and delegate to the service."""
        customer_id = request.get("customer_id")
        items = request.get("items", [])
        if not customer_id:
            return {"status": 400, "error": "customer_id is required"}
        if not items:
            return {"status": 400, "error": "at least one item is required"}

        result = self._service.place_order(
            customer_id,
            [(i["sku"], i["quantity"], i["unit_price"]) for i in items],
        )
        return {"status": 201, "body": result}
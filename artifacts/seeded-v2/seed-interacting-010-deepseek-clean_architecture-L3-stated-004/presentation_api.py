"""Presentation layer for the order placement feature.

This module only talks to the application layer. It knows nothing about
infrastructure (databases, gateways, files) — it just translates requests
into application calls and formats the results.
"""
from application_service import OrderPlacementService, OrderRequest, OrderResult


class OrderController:
    """Thin HTTP-ish controller adapting between the outside world and the app.

    properties: external
    """

    def __init__(self, service: OrderPlacementService) -> None:
        self._service = service

    def place_order(self, payload: dict) -> dict:
        request = OrderRequest(
            customer_id=payload["customer_id"],
            sku=payload["sku"],
            quantity=int(payload["quantity"]),
        )
        result: OrderResult = self._service.place_order(request)
        if not result.ok:
            return {"status": 400, "error": result.error}
        return {
            "status": 201,
            "order_id": result.order_id,
            "total": result.total,
        }

    def get_order(self, order_id: str) -> dict:
        view = self._service.get_order(order_id)
        if view is None:
            return {"status": 404, "error": "not found"}
        return {
            "status": 200,
            "order_id": view.order_id,
            "sku": view.sku,
            "quantity": view.quantity,
            "total": view.total,
        }
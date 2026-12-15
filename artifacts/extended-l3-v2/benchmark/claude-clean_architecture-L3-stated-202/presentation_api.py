"""Presentation layer exposing order placement through a simple controller API."""

from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest


class OrderController:
    """Handles incoming order placement requests and formats plain responses."""

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def place_order(self, payload: dict) -> dict:
        items = [
            OrderItemRequest(i["sku"], i["quantity"], i["unit_price_cents"])
            for i in payload["items"]
        ]
        request = PlaceOrderRequest(payload["order_id"], payload["customer_id"], items)
        response = self._order_service.place_order(request)
        return {
            "order_id": response.order_id,
            "status": response.status,
            "total_cents": response.total_cents,
            "transaction_ref": response.transaction_ref,
        }

    def get_order(self, order_id: str) -> dict:
        response = self._order_service.get_order(order_id)
        return {
            "order_id": response.order_id,
            "status": response.status,
            "total_cents": response.total_cents,
        }
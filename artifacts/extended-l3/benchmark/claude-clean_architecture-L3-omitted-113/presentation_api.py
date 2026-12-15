"""Presentation layer exposing the order placement use cases through a simple API."""

from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import OrderDomainError


class OrderController:
    """Presentation controller translating dict-based requests into use case calls."""

    def __init__(self, order_service):
        self._order_service = order_service

    def place_order(self, payload: dict) -> dict:
        try:
            items = [
                OrderItemRequest(item["product_id"], item["quantity"])
                for item in payload.get("items", [])
            ]
            request = PlaceOrderRequest(payload["customer_id"], items)
            response = self._order_service.place_order(request)
            return {"status": 201, "body": self._serialize(response)}
        except OrderDomainError as error:
            return {"status": 400, "body": {"error": str(error)}}

    def get_order(self, order_id: str) -> dict:
        try:
            response = self._order_service.get_order(order_id)
            return {"status": 200, "body": self._serialize(response)}
        except OrderDomainError as error:
            return {"status": 404, "body": {"error": str(error)}}

    def cancel_order(self, order_id: str) -> dict:
        try:
            response = self._order_service.cancel_order(order_id)
            return {"status": 200, "body": self._serialize(response)}
        except OrderDomainError as error:
            return {"status": 400, "body": {"error": str(error)}}

    def _serialize(self, response) -> dict:
        return {
            "order_id": response.order_id,
            "customer_id": response.customer_id,
            "status": response.status,
            "items": [
                {
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                    "subtotal": item.subtotal,
                }
                for item in response.items
            ],
            "total": response.total,
            "currency": response.currency,
        }
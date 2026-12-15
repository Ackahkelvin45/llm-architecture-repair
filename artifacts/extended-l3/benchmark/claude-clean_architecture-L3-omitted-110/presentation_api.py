from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderApiController:
    """Presentation-layer controller that adapts raw request payloads to use cases."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def place_order(self, payload: dict) -> dict:
        try:
            items = [
                OrderItemRequest(item["product_id"], item["quantity"])
                for item in payload.get("items", [])
            ]
            request = PlaceOrderRequest(payload["customer_id"], items)
            response = self._service.place_order(request)
            return {"status": 201, "body": self._serialize(response)}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except KeyError as exc:
            return {"status": 422, "body": {"error": f"Missing field: {exc}"}}

    def get_order(self, order_id: str) -> dict:
        try:
            response = self._service.get_order(order_id)
            return {"status": 200, "body": self._serialize(response)}
        except DomainError as exc:
            return {"status": 404, "body": {"error": str(exc)}}

    def cancel_order(self, order_id: str) -> dict:
        try:
            response = self._service.cancel_order(order_id)
            return {"status": 200, "body": self._serialize(response)}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    @staticmethod
    def _serialize(response) -> dict:
        return {
            "order_id": response.order_id,
            "customer_id": response.customer_id,
            "status": response.status,
            "total_amount": response.total_amount,
            "currency": response.currency,
            "items": response.items,
        }
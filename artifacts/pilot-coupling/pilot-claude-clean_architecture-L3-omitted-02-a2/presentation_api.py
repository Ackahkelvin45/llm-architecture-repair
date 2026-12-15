from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Presentation layer controller exposing order use cases as a request/response API."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def place_order(self, payload: dict) -> dict:
        try:
            items = [
                OrderItemRequest(
                    i["product_id"],
                    i["quantity"],
                    i["unit_price_amount"],
                    i.get("currency", "USD"),
                )
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(payload["customer_id"], items)
            response = self._service.place_order(request)
            return {"status": 201, "body": response.to_dict()}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except KeyError as exc:
            return {"status": 400, "body": {"error": f"Missing field: {exc}"}}

    def get_order(self, order_id: str) -> dict:
        try:
            response = self._service.get_order(order_id)
            return {"status": 200, "body": response.to_dict()}
        except DomainError as exc:
            return {"status": 404, "body": {"error": str(exc)}}

    def cancel_order(self, order_id: str) -> dict:
        try:
            response = self._service.cancel_order(order_id)
            return {"status": 200, "body": response.to_dict()}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
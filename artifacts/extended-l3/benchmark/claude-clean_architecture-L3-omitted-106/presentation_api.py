from application_dto import PlaceOrderRequest, PlaceOrderItemRequest
from domain_exceptions import DomainError, EntityNotFoundError


class OrderController:
    """Presentation-layer controller translating raw requests into use case calls."""

    def __init__(self, order_service):
        self._service = order_service

    def place_order(self, raw_request: dict) -> dict:
        try:
            items = [
                PlaceOrderItemRequest(i["product_id"], i["quantity"])
                for i in raw_request.get("items", [])
            ]
            request = PlaceOrderRequest(raw_request.get("customer_id"), items)
            response = self._service.place_order(request)
            return {
                "status_code": 201,
                "body": {
                    "order_id": response.order_id,
                    "status": response.status,
                    "total_amount": response.total_amount,
                    "currency": response.currency,
                },
            }
        except EntityNotFoundError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}
        except (DomainError, ValueError) as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}

    def get_order_status(self, order_id: str) -> dict:
        try:
            status = self._service.get_order_status(order_id)
            return {"status_code": 200, "body": {"order_id": order_id, "status": status}}
        except EntityNotFoundError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}
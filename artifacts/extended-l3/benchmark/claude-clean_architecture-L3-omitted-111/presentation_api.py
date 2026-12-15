from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Presentation-layer controller exposing order operations as a simple request/response API."""

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        try:
            items = [
                OrderItemRequest(product_id=i["product_id"], quantity=i["quantity"])
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(
                order_id=payload["order_id"],
                customer_id=payload["customer_id"],
                customer_name=payload["customer_name"],
                customer_email=payload["customer_email"],
                items=items,
            )
            response = self._order_service.place_order(request)
            return {
                "status_code": 201,
                "body": {
                    "order_id": response.order_id,
                    "status": response.status,
                    "total_amount": response.total_amount,
                    "currency": response.currency,
                },
            }
        except DomainError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}
        except KeyError as exc:
            return {"status_code": 422, "body": {"error": f"Missing field: {exc}"}}

    def handle_get_order_status(self, order_id: str) -> dict:
        try:
            status = self._order_service.get_order_status(order_id)
            return {"status_code": 200, "body": {"order_id": order_id, "status": status}}
        except ValueError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}
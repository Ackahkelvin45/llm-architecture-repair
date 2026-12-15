from application_service import OrderService
from application_dto import CreateOrderRequestDTO, OrderItemRequestDTO
from presentation_serializer import OrderResponseSerializer
from domain_exceptions import DomainError


class OrderAPI:
    """Presentation-layer controller exposing order operations to external clients."""

    def __init__(self, order_service: OrderService):
        self._order_service = order_service
        self._serializer = OrderResponseSerializer()

    def place_order(self, request_body: dict) -> dict:
        try:
            items = [
                OrderItemRequestDTO(
                    product_id=item["product_id"], quantity=item["quantity"]
                )
                for item in request_body.get("items", [])
            ]
            request_dto = CreateOrderRequestDTO(
                customer_id=request_body["customer_id"], items=items
            )
            response_dto = self._order_service.place_order(request_dto)
            return {
                "status_code": 201,
                "body": self._serializer.serialize(response_dto),
            }
        except DomainError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}
        except KeyError as exc:
            return {"status_code": 422, "body": {"error": f"Missing field: {exc}"}}

    def get_order(self, order_id: str) -> dict:
        try:
            response_dto = self._order_service.get_order(order_id)
            return {
                "status_code": 200,
                "body": self._serializer.serialize(response_dto),
            }
        except DomainError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}

    def cancel_order(self, order_id: str) -> dict:
        try:
            response_dto = self._order_service.cancel_order(order_id)
            return {
                "status_code": 200,
                "body": self._serializer.serialize(response_dto),
            }
        except DomainError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}
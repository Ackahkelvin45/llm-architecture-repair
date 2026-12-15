from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Presentation-layer controller translating raw request payloads into use case calls."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        try:
            items = [OrderItemRequest(**item) for item in payload.get("items", [])]
            request = PlaceOrderRequest(
                customer_id=payload["customer_id"],
                street=payload["street"],
                city=payload["city"],
                postal_code=payload["postal_code"],
                country=payload["country"],
                items=items,
                currency=payload.get("currency", "USD"),
            )
            response = self._service.place_order(request)
            return {"status": 201, "body": vars(response)}
        except DomainError as e:
            return {"status": 400, "body": {"error": str(e)}}
        except KeyError as e:
            return {"status": 422, "body": {"error": f"Missing field: {e}"}}

    def handle_get_order(self, order_id: str) -> dict:
        try:
            response = self._service.get_order(order_id)
            return {"status": 200, "body": vars(response)}
        except DomainError as e:
            return {"status": 404, "body": {"error": str(e)}}

    def handle_cancel_order(self, order_id: str) -> dict:
        try:
            response = self._service.cancel_order(order_id)
            return {"status": 200, "body": vars(response)}
        except DomainError as e:
            return {"status": 400, "body": {"error": str(e)}}
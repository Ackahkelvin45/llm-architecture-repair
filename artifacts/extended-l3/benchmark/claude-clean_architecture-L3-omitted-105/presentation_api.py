from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Presentation-layer controller translating external requests into application calls."""

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        try:
            items = [OrderItemRequest(**item) for item in payload["items"]]
            request = PlaceOrderRequest(customer_id=payload["customer_id"], items=items)
            response = self._order_service.place_order(request)
            return {"status": "ok", "data": response.__dict__}
        except DomainError as e:
            return {"status": "error", "message": str(e)}

    def handle_cancel_order(self, order_id: str) -> dict:
        try:
            response = self._order_service.cancel_order(order_id)
            return {"status": "ok", "data": response.__dict__}
        except DomainError as e:
            return {"status": "error", "message": str(e)}

    def handle_get_order(self, order_id: str) -> dict:
        try:
            response = self._order_service.get_order(order_id)
            return {"status": "ok", "data": response.__dict__}
        except DomainError as e:
            return {"status": "error", "message": str(e)}
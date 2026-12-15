from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Presentation layer controller that translates raw requests into application calls."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        try:
            items = [OrderItemRequest(**item) for item in payload["items"]]
            request = PlaceOrderRequest(customer_id=payload["customer_id"], items=items)
            response = self._service.place_order(request)
            return self._success(response)
        except DomainError as e:
            return self._error(str(e))

    def handle_get_order(self, order_id) -> dict:
        try:
            response = self._service.get_order(order_id)
            return self._success(response)
        except DomainError as e:
            return self._error(str(e))

    def handle_cancel_order(self, order_id) -> dict:
        try:
            response = self._service.cancel_order(order_id)
            return self._success(response)
        except DomainError as e:
            return self._error(str(e))

    def _success(self, response):
        return {
            "status": "ok",
            "order": {
                "order_id": response.order_id,
                "customer_id": response.customer_id,
                "status": response.status,
                "total_amount": response.total_amount,
                "currency": response.currency,
            },
        }

    def _error(self, message):
        return {"status": "error", "message": message}
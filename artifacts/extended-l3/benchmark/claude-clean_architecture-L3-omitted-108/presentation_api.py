"""Presentation layer: translates plain dict payloads into application calls."""
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Thin controller exposing order use cases through a dict-based request/response API."""

    def __init__(self, order_service):
        self._service = order_service

    def handle_place_order(self, payload):
        """Handle a place-order request. Payload: {customer_id, items: [{product_id, quantity}]}."""
        try:
            item_requests = [
                OrderItemRequest(item["product_id"], item["quantity"])
                for item in payload.get("items", [])
            ]
            request = PlaceOrderRequest(payload["customer_id"], item_requests)
            response = self._service.place_order(request)
            return self._success(self._serialize(response))
        except DomainError as exc:
            return self._error(str(exc))
        except KeyError as exc:
            return self._error(f"Missing required field: {exc}")

    def handle_get_order(self, order_id):
        """Handle a get-order request."""
        try:
            response = self._service.get_order(order_id)
            return self._success(self._serialize(response))
        except DomainError as exc:
            return self._error(str(exc))

    def handle_pay_order(self, order_id):
        """Handle a pay-order request."""
        try:
            response = self._service.pay_order(order_id)
            return self._success(self._serialize(response))
        except DomainError as exc:
            return self._error(str(exc))

    def handle_cancel_order(self, order_id):
        """Handle a cancel-order request."""
        try:
            response = self._service.cancel_order(order_id)
            return self._success(self._serialize(response))
        except DomainError as exc:
            return self._error(str(exc))

    @staticmethod
    def _serialize(order_response):
        return {
            "order_id": order_response.order_id,
            "customer_id": order_response.customer_id,
            "status": order_response.status,
            "total": order_response.total,
            "items": [
                {
                    "product_id": i.product_id,
                    "quantity": i.quantity,
                    "unit_price": i.unit_price,
                    "line_total": i.line_total,
                }
                for i in order_response.items
            ],
        }

    @staticmethod
    def _success(data):
        return {"ok": True, "data": data}

    @staticmethod
    def _error(message):
        return {"ok": False, "error": message}
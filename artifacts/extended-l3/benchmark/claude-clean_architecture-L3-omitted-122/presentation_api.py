"""Presentation-layer controllers translating raw requests into use case calls."""

from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Presentation-layer controller exposing order use cases over a simple
    dictionary-based request/response interface (stand-in for HTTP/JSON)."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def place_order(self, payload: dict) -> dict:
        """Handles a place-order request payload and returns a response dict."""
        try:
            items = [
                OrderItemRequest(product_id=i["product_id"], quantity=i["quantity"])
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(
                customer_id=payload["customer_id"],
                items=items,
                currency=payload.get("currency", "USD"),
            )
            response = self._service.place_order(request)
            return {
                "status": "success",
                "data": {
                    "order_id": response.order_id,
                    "status": response.status,
                    "total_amount": response.total_amount,
                    "currency": response.currency,
                },
            }
        except DomainError as e:
            return {"status": "error", "message": str(e)}
        except KeyError as e:
            return {"status": "error", "message": f"Missing field: {e}"}

    def cancel_order(self, order_id: str) -> dict:
        """Handles a cancel-order request and returns a response dict."""
        try:
            self._service.cancel_order(order_id)
            return {"status": "success", "message": f"Order {order_id} cancelled"}
        except DomainError as e:
            return {"status": "error", "message": str(e)}

    def get_order(self, order_id: str) -> dict:
        """Handles a get-order request and returns a response dict."""
        try:
            order = self._service.get_order(order_id)
            return {
                "status": "success",
                "data": {
                    "order_id": order.order_id,
                    "customer_id": order.customer_id,
                    "status": order.status.value,
                    "total_amount": order.total().amount,
                    "currency": order.currency,
                },
            }
        except DomainError as e:
            return {"status": "error", "message": str(e)}
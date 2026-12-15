"""Presentation layer exposing the order use cases through a simple controller API."""

from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemDTO
from domain_exceptions import OrderDomainError


class OrderController:
    """Adapts raw request dictionaries into application calls and formats responses."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def place_order(self, payload: dict) -> dict:
        """Handle a place-order request payload and return a response dict."""
        try:
            items = [
                OrderItemDTO(i["product_id"], i["quantity"], i["unit_price"])
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(
                customer_id=payload["customer_id"],
                items=items,
                currency=payload.get("currency", "USD"),
            )
            response = self._service.place_order(request)
            return {
                "status": "ok",
                "order_id": response.order_id,
                "order_status": response.status,
                "total_amount": response.total_amount,
                "currency": response.currency,
            }
        except OrderDomainError as exc:
            return {"status": "error", "message": str(exc)}
        except KeyError as exc:
            return {"status": "error", "message": f"Missing field: {exc}"}

    def cancel_order(self, order_id: str) -> dict:
        """Handle a cancel-order request and return a response dict."""
        try:
            self._service.cancel_order(order_id)
            return {"status": "ok", "order_id": order_id, "order_status": "CANCELLED"}
        except OrderDomainError as exc:
            return {"status": "error", "message": str(exc)}

    def get_status(self, order_id: str) -> dict:
        """Handle a get-status request and return a response dict."""
        try:
            status = self._service.get_order_status(order_id)
            return {"status": "ok", "order_id": order_id, "order_status": status}
        except OrderDomainError as exc:
            return {"status": "error", "message": str(exc)}
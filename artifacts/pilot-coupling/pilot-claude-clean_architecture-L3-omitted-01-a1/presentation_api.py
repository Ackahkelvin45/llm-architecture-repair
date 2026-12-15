"""Presentation layer exposing the order placement use case via a controller-style API."""

from application_dto import PlaceOrderRequest, OrderItemDTO
from domain_exceptions import DomainError


class OrderController:
    """Translates raw request payloads into application calls and formats responses."""

    def __init__(self, order_service):
        self._service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        """Handle a place-order request payload and return a response dict with status."""
        try:
            items = [OrderItemDTO(i["product_id"], i["quantity"]) for i in payload["items"]]
            request = PlaceOrderRequest(
                customer_id=payload["customer_id"],
                items=items,
                street=payload["street"],
                city=payload["city"],
                postal_code=payload["postal_code"],
                country=payload["country"],
            )
            response = self._service.place_order(request)
            return {"status_code": 201, "body": response.to_dict()}
        except DomainError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}
        except KeyError as exc:
            return {"status_code": 422, "body": {"error": f"Missing field: {exc}"}}

    def handle_get_order(self, order_id: str) -> dict:
        """Handle a get-order-by-id request and return a response dict with status."""
        try:
            response = self._service.get_order(order_id)
            return {"status_code": 200, "body": response.to_dict()}
        except DomainError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}
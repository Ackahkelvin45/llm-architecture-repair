"""Presentation layer module exposing an order placement controller."""

from application_service import OrderPlacementService, PlaceOrderRequest


class OrderController:
    """Presentation layer controller translating incoming request payloads
    into application use case calls and formatting the response."""

    def __init__(self, order_service: OrderPlacementService):
        self._order_service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        request = PlaceOrderRequest(
            customer_id=payload["customer_id"],
            items=payload["items"],
            currency=payload.get("currency", "USD"),
        )
        response = self._order_service.place_order(request)
        return {
            "order_id": response.order_id,
            "total_amount": response.total_amount,
            "status": response.status,
        }
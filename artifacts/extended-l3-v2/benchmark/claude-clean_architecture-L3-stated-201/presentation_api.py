from application_service import OrderPlacementService
from application_dto import PlaceOrderRequest


class OrderController:
    """Presentation-layer controller exposing the order placement endpoint."""

    def __init__(self, service: OrderPlacementService):
        self._service = service

    def handle_place_order(self, payload: dict) -> dict:
        request = PlaceOrderRequest(payload["customer_id"], payload["items"])
        result = self._service.place_order(request)
        return {
            "order_id": result.order_id,
            "status": result.status,
            "total_amount": result.total_amount,
        }
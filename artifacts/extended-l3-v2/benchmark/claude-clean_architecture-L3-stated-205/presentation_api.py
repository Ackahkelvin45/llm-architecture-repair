from application_service import OrderService
from application_dto import PlaceOrderRequest
from application_exceptions import OrderValidationError, PaymentDeclinedError
from presentation_serializer import OrderResultSerializer


class OrderApiController:
    """Presentation-layer controller exposing the order placement endpoint."""

    def __init__(self, order_service: OrderService, serializer: OrderResultSerializer = None):
        self._order_service = order_service
        self._serializer = serializer or OrderResultSerializer()

    def handle_place_order(self, payload):
        try:
            request = PlaceOrderRequest(payload["customer_id"], payload["items"])
            result = self._order_service.place_order(request)
            return {"status_code": 200, "body": self._serializer.to_dict(result)}
        except OrderValidationError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}
        except PaymentDeclinedError as exc:
            return {"status_code": 402, "body": {"error": str(exc)}}
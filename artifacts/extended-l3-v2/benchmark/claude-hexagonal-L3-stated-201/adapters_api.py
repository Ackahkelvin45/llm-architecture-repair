from ports_input import PlaceOrderPort
from core_exceptions import OrderValidationError, OrderNotFoundError


class OrderApiAdapter:
    """Driving adapter exposing the order placement use case as an API surface.

    Translates raw request dictionaries into calls against the
    PlaceOrderPort boundary and formats responses/errors for callers,
    keeping transport concerns separate from business logic.
    """

    def __init__(self, place_order_port: PlaceOrderPort):
        self._port = place_order_port

    def handle_place_order_request(self, request):
        try:
            customer_id = request["customer_id"]
            items = request["items"]
            result = self._port.place_order(customer_id, items)
            return {"status_code": 201, "body": result}
        except OrderValidationError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}
        except OrderNotFoundError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}
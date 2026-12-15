"""Adapter translating HTTP-like input into an inbound command."""
from ports_order import OrderRequestValidator, OrderResult


class HttpRequest:
    """A minimal representation of an inbound HTTP request."""

    def __init__(self, body: dict) -> None:
        self.body = body


class PlaceOrderHttpCommand:
    """Adapts a raw HTTP payload into a PlaceOrderCommand shape."""

    def __init__(self, request: HttpRequest) -> None:
        self.order_id = request.body.get("order_id", "")
        self.customer_id = request.body.get("customer_id", "")
        self.items = [
            (item["sku"], item["quantity"], item["unit_price"])
            for item in request.body.get("items", [])
        ]


class HttpOrderController:
    """Inbound HTTP adapter that validates and forwards order requests."""

    def __init__(self, handler) -> None:
        self._handler = handler
        self._validator = OrderRequestValidator()

    def place_order(self, request: HttpRequest) -> OrderResult:
        command = PlaceOrderHttpCommand(request)
        self._validator.validate(command)
        return self._handler(command)
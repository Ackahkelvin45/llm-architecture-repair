"""A minimal presentation-layer facade over the application layer."""

from presentation_dto import PlaceOrderRequest, OrderResponse


class OrderApiController:
    """Translates inbound requests into use case calls and shapes responses."""

    def __init__(self, handler):
        self._handler = handler

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        """Handle a place-order request and return an OrderResponse."""
        result = self._handler.handle(
            request.customer_id,
            request.sku,
            request.quantity,
            request.unit_price,
        )
        if not result.success:
            return OrderResponse("", "rejected", 0.0, result.error)
        return OrderResponse(
            order_id=result.order.id,
            status=result.order.status,
            total=result.total(),
            message="order placed",
        )
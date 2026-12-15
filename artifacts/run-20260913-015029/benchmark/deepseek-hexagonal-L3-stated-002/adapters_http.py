from core_entity import OrderService, InvalidOrderError
from ports_repository import OrderStore


class OrderHttpAdapter:
    """Translates HTTP-like requests into service calls.

    properties: stateful
    """

    def __init__(self, store: OrderStore) -> None:
        self._service = OrderService(store)  # depends on core interface only

    def handle_approve(self, order_id: str) -> dict[str, object]:
        """Handle an approval request, returning a response payload."""
        try:
            order = self._service.approve(order_id)
            return {
                "status": 200,
                "order_id": order.order_id,
                "approved": order.approved,
            }
        except InvalidOrderError as exc:
            return {"status": 400, "error": str(exc)}
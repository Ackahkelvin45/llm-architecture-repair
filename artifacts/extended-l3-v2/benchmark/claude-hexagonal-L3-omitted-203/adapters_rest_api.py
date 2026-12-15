from core_order_service import OrderService
from core_exceptions import DomainError, OrderNotFoundError


class OrderController:
    """Driving adapter exposing order-placement use cases through a request/response API."""

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def handle_place_order(self, request):
        try:
            order = self._order_service.place_order(
                request.get("customer_id"), request.get("items", [])
            )
            return {"status": 201, "body": self._to_dict(order)}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def handle_get_order(self, order_id):
        try:
            order = self._order_service.get_order(order_id)
            return {"status": 200, "body": self._to_dict(order)}
        except OrderNotFoundError as exc:
            return {"status": 404, "body": {"error": str(exc)}}

    @staticmethod
    def _to_dict(order):
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "total_amount": order.total_amount(),
            "items": [
                {
                    "product_id": i.product_id,
                    "unit_price": i.unit_price,
                    "quantity": i.quantity,
                }
                for i in order.items
            ],
        }